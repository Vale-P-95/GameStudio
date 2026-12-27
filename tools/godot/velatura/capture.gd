## Pictures to teach a light to a small network, taken from a land.
##
## Usage: godot --path . --rendering-method forward_plus --resolution 960x540 \
##   res://tools/godot/velatura/capture.tscn -- <land> <out_dir> <zones.json>
## A zone is {"name", "centre": [x, z], "eyes": [[x, height, z, turn, pitch, fov, hour], ...]}.
## For each zone it writes the depth seen from DIRECTIONS sides of the sky (`sky.f32`, without
## grass) and, for each eye, the picture and its depth. The teacher works out from them how much
## sky each point sees, things out of the picture included.
## With "things" (see things.gd) people, creatures and objects stand in the zone and `eyes` is how
## many eyes look at them. `sky.f32` then holds them alone: the land comes from the zone named by
## "land", which has the same centre and no things, and `things.json` says so.
extends "res://tools/godot/land_views.gd"

const DepthTap := preload("res://tools/godot/velatura/depth_tap.gd")
const Things := preload("res://tools/godot/velatura/things.gd")
const DIRECTIONS := 48
const MAP := 1440
const SPAN := 84.0
const REACH := 220.0
const LOWEST := 0.06

var _tap := DepthTap.new()
var _things := Things.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var camera := Camera3D.new()
	camera.far = 4000.0
	camera.compositor = Compositor.new()
	camera.compositor.compositor_effects = [_tap]
	add_child(camera)
	camera.current = true
	# With several points per pixel the plain depth stays empty.
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var from := Time.get_ticks_msec()
	# The specks of the warm up only cost time here: nobody plays.
	get_tree().node_added.connect(
		func(node: Node) -> void:
			if node is PaintWarmup:
				node.queue_free.call_deferred()
	)
	await _build_land(args[0])
	add_child(_things)
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	for i in 3:
		await get_tree().process_frame
	print("built in %d s" % ((Time.get_ticks_msec() - from) / 1000))
	for zone: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(args[2])):
		var out := args[1].path_join(zone["name"])
		if FileAccess.file_exists(out.path_join("done")):
			continue
		DirAccess.make_dir_recursive_absolute(out)
		from = Time.get_ticks_msec()
		_put_things(zone)
		if zone.has("things"):
			var card := {"land": zone["land"], "things": _things.names}
			FileAccess.open(out.path_join("things.json"), FileAccess.WRITE).store_string(
				JSON.stringify(card)
			)
		if not FileAccess.file_exists(out.path_join("sky.json")):
			await _look_from_sky(zone, out)
		print("%s: sky in %d s" % [zone["name"], (Time.get_ticks_msec() - from) / 1000])
		from = Time.get_ticks_msec()
		# Only the depth is needed: no light and no shadow, or each eye takes half a minute.
		var plain: bool = zone.get("plain", true)
		_world.get("sun").shadow_enabled = not plain
		get_viewport().debug_draw = (
			Viewport.DEBUG_DRAW_UNSHADED if plain else Viewport.DEBUG_DRAW_DISABLED
		)
		var index := 0
		for eye: Array in zone["eyes"]:
			await _look(camera, eye, out.path_join("eye_%03d" % index))
			index += 1
		print("%s: %d eyes in %d s" % [zone["name"], index, (Time.get_ticks_msec() - from) / 1000])
		FileAccess.open(out.path_join("done"), FileAccess.WRITE).store_string("ok")
	OS.kill(OS.get_process_id())


## A side of the sky, spread evenly above LOWEST.
static func side(index: int) -> Vector3:
	var up := lerpf(1.0, LOWEST, (index + 0.5) / DIRECTIONS)
	var turn := index * PI * (3.0 - sqrt(5.0))
	var flat := sqrt(1.0 - up * up)
	return Vector3(cos(turn) * flat, up, sin(turn) * flat)


func _look_from_sky(zone: Dictionary, out: String) -> void:
	for ring in _world.ground.grass:
		ring.visible = false
	var centre := Vector3(zone["centre"][0], 0.0, zone["centre"][1])
	centre.y = _world.height_at(centre.x, centre.z) + 3.0
	var room := SubViewport.new()
	room.size = Vector2i(MAP, MAP)
	room.world_3d = get_viewport().find_world_3d()
	room.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	room.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	room.positional_shadow_atlas_size = 0
	add_child(room)
	var tap := DepthTap.new()
	var eye := Camera3D.new()
	eye.compositor = Compositor.new()
	eye.compositor.compositor_effects = [tap]
	room.add_child(eye)
	eye.current = true
	if zone.has("things"):
		eye.cull_mask = Things.LAYER
	# The levels of detail go by distance, so the eye stays in the middle and also sees behind.
	RenderingServer.camera_set_orthogonal(eye.get_camera_rid(), SPAN, -REACH, REACH)
	var sun: DirectionalLight3D = _world.get("sun")
	var had_shadow := sun.shadow_enabled
	sun.shadow_enabled = false
	var main := get_viewport().get_camera_3d()
	main.cull_mask = 0
	# The ground is finest under the main eye: elsewhere it rises over the steps and covers them.
	main.global_position = centre
	main.look_at(centre + Vector3.DOWN, Vector3.RIGHT)
	get_viewport().debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	var file := FileAccess.open(out.path_join("sky.f32"), FileAccess.WRITE)
	var frames: Array = []
	var turns: Array[Transform3D] = []
	for i in DIRECTIONS:
		var way := side(i)
		eye.look_at_from_position(
			centre, centre - way, Vector3.UP if way.y < 0.99 else Vector3.RIGHT
		)
		turns.append(eye.global_transform)
	_turn(eye, turns[0])
	for k in 6:
		await get_tree().process_frame
	# The land stands still and the picture of the main eye is not drawn.
	get_tree().paused = true
	RenderingServer.viewport_set_disable_3d(get_viewport().get_viewport_rid(), true)
	var written := 0
	var asked := 0
	while written < DIRECTIONS:
		if asked < DIRECTIONS and asked - written < 3:
			tap.row[asked] = turns[asked]
			_turn(eye, turns[asked])
			asked += 1
		elif not tap.row.is_empty():
			_turn(eye, tap.row.values()[0])
		await get_tree().process_frame
		while tap.got.has(written):
			file.store_buffer(tap.got[written])
			tap.got.erase(written)
			var t := turns[written]
			var axes := [_list(t.basis.x), _list(t.basis.y), _list(t.basis.z)]
			frames.append(axes + [_list(t.origin), _rows(tap.projection)])
			written += 1
	file.close()
	FileAccess.open(out.path_join("sky.json"), FileAccess.WRITE).store_string(
		JSON.stringify(frames)
	)
	get_tree().paused = false
	RenderingServer.viewport_set_disable_3d(get_viewport().get_viewport_rid(), false)
	room.queue_free()
	sun.shadow_enabled = had_shadow
	main.cull_mask = 0xFFFFF
	for ring in _world.ground.grass:
		ring.visible = true


## Fills the zone with its things, if it has any, and turns the number of eyes into eyes on them.
func _put_things(zone: Dictionary) -> void:
	_things.clear()
	if not zone.has("things"):
		return
	_things.scatter(zone["things"], Vector2(zone["centre"][0], zone["centre"][1]), _floor)
	var eyes: Array = []
	for i in int(zone["eyes"]):
		var eye := _things.eye_towards(i % _things.spots.size())
		if not eye.is_empty():
			var at: Vector3 = eye[0]
			eyes.append([at.x, at.y - _floor(at.x, at.z), at.z, eye[1], eye[2], eye[3], 13.0])
	zone["eyes"] = eyes


func _turn(eye: Camera3D, to: Transform3D) -> void:
	eye.global_transform = to
	RenderingServer.camera_set_transform(eye.get_camera_rid(), to)
	RenderingServer.camera_set_orthogonal(eye.get_camera_rid(), SPAN, -REACH, REACH)


func _look(camera: Camera3D, eye: Array, path: String) -> void:
	if get_viewport().debug_draw == Viewport.DEBUG_DRAW_DISABLED:
		await _set_light(str(eye[6]))
	camera.fov = eye[5]
	camera.global_position = Vector3(eye[0], _floor(eye[0], eye[2]) + eye[1], eye[2])
	camera.rotation = Vector3(eye[4], eye[3], 0.0)
	for i in 2:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	await get_tree().process_frame
	_tap.seen_from = camera.global_transform
	_tap.wanted = true
	while _tap.wanted:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path + ".png")
	FileAccess.open(path + ".f32", FileAccess.WRITE).store_buffer(_tap.bytes)
	var t := camera.global_transform
	var card := {
		"size": [_tap.size.x, _tap.size.y],
		"basis": [_list(t.basis.x), _list(t.basis.y), _list(t.basis.z)],
		"origin": _list(t.origin),
		"projection": _rows(_tap.projection)
	}
	FileAccess.open(path + ".json", FileAccess.WRITE).store_string(JSON.stringify(card))


static func _list(v: Vector3) -> Array:
	return [v.x, v.y, v.z]


static func _rows(p: Projection) -> Array:
	var all: Array = []
	for column in 4:
		for row in 4:
			all.append(p[column][row])
	return all
