extends "res://tools/godot/harbour_occluder_check.gd"
## Looks for what occlusion culling hides by mistake while the eye moves: the same frame is drawn
## twice, with and without it, and the two must be the same picture. A thing that vanishes for one
## frame shows here; `harbour_occluder_check.tscn`, which looks at still views, may miss it.
##
##   godot --path . --resolution 480x270 res://tools/godot/harbour_occluder_walk.tscn -- <key=value>
##
## part=0/8       the routes it walks, of how many parts (run two at a time: about 0.3 s a frame)
## step=0.5       metres from one frame to the next
## turns=0,90     ways it looks along each route (degrees)
## spin=0         degrees it turns at each frame
## light=narrows_dusk
## rays=2048      rays for each processor thread. What is hidden depends on threads x rays: with 4
##                threads 2048 is as fine as 512, the value of the game, on a PC with 16
## still=x,y,z,turn;...   looks at these eyes for 60 frames instead of walking
##
## Run it with this in `override.cfg` beside project.godot (and take the file away afterwards):
##   [rendering]
##   occlusion_culling/jitter_projection=false
## Otherwise the engine hides a thing only after nine frames covered, and at half a metre a frame
## that is more than four metres: what the player would see vanish would not show here.
##
## "GONE" says where, how many points, which models, and which occluders stand before them: the one
## fuller than what is seen goes in HarbourOccluders.LOOSE.

## Each model in a colour of its own: two of them in one place had the same, and one that vanished
## before the other did not show.
const OWN := """shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, ambient_light_disabled;
instance uniform vec3 own = vec3(0.0);
void fragment() {
	ALBEDO = mix(own / 12.92, pow((own + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), own));
}
"""
const SIZE := Vector2i(480, 270)
## Frames before the first is counted: the engine builds the occluders in the background.
const SETTLES := 40
## The same at the start of each route, and with the delay of the engine (see above).
const TURNS_ROUND := 2
const TURNS_ROUND_LATE := 12
const JITTER := "rendering/occlusion_culling/jitter_projection"
const STILL_FRAMES := 60
## Points of the picture between two of the rays that look for what is hidden, or a little more.
const CELL := 6
## Names written for one frame.
const TOLD := 4
## How far the eye stays from a wall behind it (m), and the layer of the walls.
const ROOM := 0.25
const WORLD := 1

var _asked := {
	"part": "0/1",
	"step": "0.5",
	"turns": "0,90,180,270",
	"spin": "0",
	"light": "narrows_noon",
	"rays": "2048",
	"still": ""
}
## The eyes of each route, looking each way: [title, turn, eyes].
var _walks: Array[Array] = []
var _titles := {}
var _painted: Array[String] = ["nothing"]
var _open_view: SubViewport
var _hiding_view: SubViewport
var _late := TURNS_ROUND
var _frames := 0
var _wrong := 0


func _enter_tree() -> void:
	for arg in OS.get_cmdline_user_args():
		_asked[arg.get_slice("=", 0)] = arg.get_slice("=", 1)
	get_tree().node_added.connect(
		func(added: Node) -> void:
			if added is NarrowsZone:
				(added as NarrowsZone).current_preset = _asked["light"]
	)


func _places(level: NarrowsZone, _args: PackedStringArray) -> Array[Transform3D]:
	_paint.shader.code = OWN
	print("OCCLUDERS|%s|%s" % [level.occluded, level.current_preset])
	for turn: float in _asked["turns"].split_floats(","):
		for title: String in level.data["percorsi"]:
			_walks.append([title, turn, _eyes_along(level, title, turn)])
	for seen: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		if seen.mesh != null:
			_titles[_key(seen)] = str(level.get_path_to(seen))
	return []


func _look(_eyes: Array[Transform3D]) -> void:
	RenderingServer.viewport_set_occlusion_rays_per_thread(int(_asked["rays"]))
	get_viewport().disable_3d = true
	_open_view = _view(false)
	_hiding_view = _view(true)
	if ProjectSettings.get_setting(JITTER, true):
		_late = TURNS_ROUND_LATE
		print("WARNING|%s is on: what vanishes for less than nine frames is not seen" % JITTER)
	for frame in SETTLES:
		await RenderingServer.frame_post_draw
	if _asked["still"] != "":
		for eye: String in _asked["still"].split(";"):
			var at := eye.split_floats(",")
			await _stare(_eye_at(Vector3(at[0], at[1], at[2]), at[3], 0.0), eye)
	else:
		await _walk_all()
	print("END|%d frames|%d wrong" % [_frames, _wrong])


func _view(hiding: bool) -> SubViewport:
	var view := SubViewport.new()
	view.size = SIZE
	view.world_3d = get_viewport().world_3d
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.mesh_lod_threshold = 24.0
	view.positional_shadow_atlas_size = 0
	view.use_occlusion_culling = hiding
	add_child(view)
	var eye := Camera3D.new()
	eye.far = _eye.far
	eye.cull_mask = SHOWN
	view.add_child(eye)
	eye.make_current()
	return view


## The eye follows Wren from behind, and like the camera of the game it stops before a wall.
func _eyes_along(level: NarrowsZone, title: String, turn: float) -> Array[Transform3D]:
	var eyes: Array[Transform3D] = []
	var space := level.get_world_3d().direct_space_state
	var places := Walk.places_along(level.data["percorsi"][title], float(_asked["step"]))
	for i in places.size():
		var head := Vector3(places[i].x, places[i].y + EYES, places[i].z)
		var eye := _eye_at(head, turn + i * float(_asked["spin"]), BEHIND)
		var back := (eye.origin - head).normalized()
		var ray := PhysicsRayQueryParameters3D.create(head, eye.origin + back * ROOM, WORLD)
		var wall := space.intersect_ray(ray)
		if not wall.is_empty():
			var free: float = maxf(head.distance_to(wall["position"]) - ROOM, 0.0)
			eye.origin = head + back * free
		eyes.append(eye)
	return eyes


func _walk_all() -> void:
	var part := int(_asked["part"].get_slice("/", 0))
	var of := int(_asked["part"].get_slice("/", 1))
	for i in _walks.size():
		if i % of == part:
			await _walk_along(_walks[i][0], _walks[i][1], _walks[i][2])


func _walk_along(title: String, turn: float, eyes: Array[Transform3D]) -> void:
	# A jump to the start of a route is not a movement: the first place is looked at until it settles.
	for i in _late:
		await _gone(eyes[0], false)
	var wrong := 0
	var worst := 0
	for eye in eyes:
		var points := await _gone(eye, true)
		if points > 0:
			wrong += 1
			worst = maxi(worst, points)
	_frames += eyes.size()
	_wrong += wrong
	print("ROUTE|%s|%d|%d frames|%d wrong|%d points" % [title, turn, eyes.size(), wrong, worst])


func _stare(eye: Transform3D, title: String) -> void:
	var wrong := 0
	for frame in _late + STILL_FRAMES:
		var points := await _gone(eye, frame >= _late and wrong == 0)
		if points > 0 and frame >= _late:
			wrong += 1
	_frames += STILL_FRAMES
	_wrong += wrong
	print("STILL|%s|%d wrong of %d" % [title, wrong, STILL_FRAMES])


## The points that are not the same with occlusion culling, seen from `eye` in this one frame.
func _gone(eye: Transform3D, tell: bool) -> int:
	for view: SubViewport in [_open_view, _hiding_view]:
		view.get_camera_3d().global_transform = eye
	await RenderingServer.frame_post_draw
	var open := _points_of(_open_view)
	var hidden := _points_of(_hiding_view)
	if open == hidden:
		return 0
	var count := 0
	var colours := {}
	var around := Rect2i()
	for i in range(0, open.size(), 3):
		if open.slice(i, i + 3) == hidden.slice(i, i + 3):
			continue
		@warning_ignore("integer_division")
		var point := Rect2i(i / 3 % SIZE.x, i / 3 / SIZE.x, 1, 1)
		around = point if count == 0 else around.merge(point)
		colours[Vector3i(open[i], open[i + 1], open[i + 2])] = true
		count += 1
	if tell:
		var turn := rad_to_deg(eye.basis.get_euler().y)
		var whose := _whose(colours)
		var before := _before(around)
		print("GONE|%d points|%s|%.1f|%s" % [count, eye.origin, turn, around])
		print("  %s\n  before them: %s" % [whose, before])
	return count


func _points_of(view: SubViewport) -> PackedByteArray:
	var image := view.get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	return image.get_data()


## The models painted in these colours.
func _whose(colours: Dictionary) -> Array[String]:
	var titles: Array[String] = []
	for colour: Vector3i in colours:
		var number := colour.x + colour.y * 256 + colour.z * 65536
		titles.append(_painted[number] if number < _painted.size() else "?")
	return titles.slice(0, TOLD)


## The occluders before what vanished in `gone` or close beside it, and how far they are (m).
func _before(gone: Rect2i) -> Array[String]:
	var eye := _open_view.get_camera_3d()
	var near := gone.grow(CELL)
	var titles: Array[String] = []
	var number := 0
	for hiding: OccluderInstance3D in find_children("*", "OccluderInstance3D", false, false):
		number += 1
		var nearest := INF
		for corner: Vector2i in [
			gone.get_center(),
			near.position,
			near.end,
			Vector2i(near.position.x, near.end.y),
			Vector2i(near.end.x, near.position.y)
		]:
			var from := eye.project_ray_origin(Vector2(corner))
			nearest = minf(nearest, _met(hiding, from, eye.project_ray_normal(Vector2(corner))))
		if nearest < INF:
			titles.append("%s %.1f" % [_names[number], nearest])
	return titles


## How far the ray meets `hiding`, or INF.
func _met(hiding: OccluderInstance3D, from: Vector3, way: Vector3) -> float:
	var shape := hiding.occluder as ArrayOccluder3D
	var back := hiding.global_transform.affine_inverse()
	from = back * from
	way = back.basis * way
	var nearest := INF
	for i in range(0, shape.indices.size(), 3):
		var met: Variant = Geometry3D.ray_intersects_triangle(
			from,
			way,
			shape.vertices[shape.indices[i]],
			shape.vertices[shape.indices[i + 1]],
			shape.vertices[shape.indices[i + 2]]
		)
		if met != null:
			nearest = minf(
				nearest, (hiding.global_transform.basis * ((met as Vector3) - from)).length()
			)
	return nearest


func _model(mesh: Mesh, paint: Material, layer: int, at: Transform3D) -> MeshInstance3D:
	var model := super(mesh, paint, layer, at)
	if layer == SHOWN:
		var number := _painted.size()
		_painted.append(_titles.get(_key(model), "?"))
		@warning_ignore("integer_division")
		var own := Vector3(number % 256, number / 256 % 256, number / 65536) / 255.0
		model.set_instance_shader_parameter(&"own", own)
	else:
		model.visible = false
	return model


func _key(model: MeshInstance3D) -> String:
	return "%d %s" % [model.mesh.get_instance_id(), model.global_position]
