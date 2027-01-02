## Films boat, raft and landings with the tide, in the real harbour: a still camera while the sea
## goes from one height to another, or Wren walking and riding the raft.
##
##   godot --path . --fixed-fps 12 --resolution 960x540 \
##     res://tools/godot/harbour_tide_film.tscn -- \
##     <shots.json> <shot,shot|all> <folder> [still] [before]
##
## A shot: {"light": "narrows_dusk", "eye": [x,y,z], "at": [x,y,z], "fov": 50, "seconds": 8,
## "sea": [from, to], "wren": [[x,z],...], "ride": 2, "far": true, "from": 3}. "ride": after that
## corner of hers she waits for the raft to take her over; "far": the raft begins at the beach;
## "from" begins that many seconds in. Frames land in <folder>/<shot>/0000.jpg, FPS a second;
## with "still" only the first and the last. Frames already there are kept: after a stop for lack of
## memory, the same command goes on from where it was. "before": boat, raft and landings do not
## follow the sea. In a shot "swell" is half the height of the waves out at sea (m), for a rough
## day; "stiff": the boat only goes up and down with half the wave, as it did before it floated by
## its weight. "alive": the water moves Wren and what floats; "things": [[kind, x, z, height over
## the sea, turned by (deg)],...] of data/galleggianti.json; "pace": share of her steps she takes,
## one for each corner after the first; 0 and she stands there to the end.
extends Node3D

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const FPS := 12
const TICKS := 60
const REACHED := 0.35
## Ticks before a shot begins, and pictures drawn before the first that counts: the shadows settle.
const SETTLES := 40
const WARMS := 3
## Seconds the sea stands still at the two ends of a shot.
const RESTS := 0.8
const HELD := 12
const PRESS_EVERY := 9
## Left out, behind walls or out of the picture: the whole harbour takes more memory than the cloud
## has without a graphics card (docs/errori/E-270102-il-porto-in-forward-su.md).
const UNSEEN: Array[NodePath] = [
	^"RelittoDentro", ^"Relitto", ^"Cantina", ^"Corderia", ^"Vedetta", ^"Orti"
]
const SHOWN: Array[String] = ["Rocks", "Boulders", "BeachEnd", "Pines", "PinetaAlberi"]

var _level: NarrowsZone
var _eye: Camera3D
var _shot: Dictionary
var _next := 1
var _held := 0
var _nearest := INF


func _ready() -> void:
	# Without a graphics card only the frames that are kept are drawn. What is not
	# drawn piles up in memory: --fixed-fps must be FPS, so that hardly anything is left out.
	RenderingServer.render_loop_enabled = false
	var args := OS.get_cmdline_user_args()
	var shots: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var names := PackedStringArray(shots.keys()) if args[1] == "all" else args[1].split(",")
	_level = LEVEL.instantiate()
	_level.with_tide = true
	_lighten()
	if args.has("before"):
		_level.get_node("Marea").free()
	add_child(_level)
	for frame in 3:
		await get_tree().process_frame
	# The welcome card would hold the game still, and would be in the picture.
	for screen: PresetScreen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	get_tree().paused = false
	# Frames are far apart in time: what blends one with the next would leave trails.
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	get_viewport().scaling_3d_scale = 1.0
	_eye = Camera3D.new()
	add_child(_eye)
	_level.player.read_device_input = false
	for title in names:
		_shot = shots[title]
		await _film(args[2].path_join(title), args.has("still"))
	get_tree().quit()


func _film(folder: String, still: bool) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	_level.show_light(_shot["light"])
	_sea().level = _shot["sea"][0]
	_roughen(_shot.get("swell", 0.22))
	_sea().alive = _shot.get("alive", false)
	_throw_things()
	_eye.fov = _shot.get("fov", 50.0)
	_eye.look_at_from_position(_point("eye"), _point("at"))
	_eye.make_current()
	_level.carriers[1].freed = true
	_level.carriers[1]._along = 1.0 if _shot.get("far", false) else 0.0
	_next = 1
	_nearest = INF
	if _shot.has("wren"):
		_level._put(_corner(0), MovementMath.yaw_of(_corner(1) - _corner(0)))
	else:
		_level.go_to(_level.start_place)
	_eye.make_current()
	for tick in SETTLES:
		await get_tree().physics_frame
	for warm in WARMS:
		await _draw()
	var seconds: float = _shot["seconds"]
	var begins := int(float(_shot.get("from", 0.0)) * TICKS)
	var every := int(float(TICKS) / FPS)
	var last := int(seconds * TICKS)
	var saved := 0
	for tick in last + 1:
		var share := clampf((float(tick) / TICKS - RESTS) / (seconds - RESTS * 2.0), 0.0, 1.0)
		_sea().level = lerpf(_shot["sea"][0], _shot["sea"][1], smoothstep(0.0, 1.0, share))
		if _shot.has("wren"):
			_step()
		if _shot.get("stiff", false):
			_hold_stiff()
		await get_tree().physics_frame
		var kept := tick in [0, last] if still else tick >= begins and tick % every == 0
		if not kept:
			continue
		var file := "%s/%04d.jpg" % [folder, saved]
		saved += 1
		if FileAccess.file_exists(file):
			continue
		await _draw()
		get_viewport().get_texture().get_image().save_jpg(file, 0.93)
		print(file.get_basename().right(20), " at ", Time.get_ticks_msec() / 1000, " s")


func _throw_things() -> void:
	var old := _sea().get_node_or_null("Drift")
	if old != null:
		old.free()
	if not _shot.has("things"):
		return
	var drift := SeaDrift.new()
	drift.name = "Drift"
	drift.set_up(_sea(), _sea().stream)
	drift.wren = _level.player
	_sea().add_child(drift)
	for spec: Array in _shot["things"]:
		var at := Vector3(spec[1], _sea().level + float(spec[3]), spec[2])
		drift.drop(spec[0], Transform3D(Basis(Vector3.UP, deg_to_rad(spec[4])), at), true)


func _roughen(swell: float) -> void:
	_sea().swell = swell
	for drawn: MeshInstance3D in _level.find_children("*", "MeshInstance3D", true, false):
		for paint: Material in [drawn.material_override, drawn.material_overlay]:
			if paint is ShaderMaterial and paint.get_shader_parameter(&"sea_map") != null:
				paint.set_shader_parameter(&"swell", swell)


func _hold_stiff() -> void:
	var works: TideWorks = _level.get_node("Marea")
	var bob := works._wave(TideWorks.BOAT) * 0.5
	works.hull.place = works._boat_at(TideWorks.boat_pose(_sea().level), bob)
	works.hull.speed = Vector3.ZERO
	works.hull.turning = Vector3.ZERO


func _draw() -> void:
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false


func _lighten() -> void:
	get_node("/root/PipelineWarmup").set_process(false)
	for room in _level.find_children("*", "LitRoom", true, false):
		room.free()
	for plants: ShorePlants in _level.find_children("*", "ShorePlants", true, false):
		if not SHOWN.has(String(plants.name)) and plants.get_parent() is not HarbourShore:
			plants.free()
	for path in UNSEEN:
		# In sight, and the cloud has room for it: "wreck" after the other words.
		if path == ^"Relitto" and OS.get_cmdline_user_args().has("wreck"):
			continue
		if _level.has_node(path):
			_level.get_node(path).free()


func _step() -> void:
	var wren := _level.player
	wren.input.move = Vector2.ZERO
	wren.input.jump_pressed = false
	var raft := _level.carriers[1]
	if _next >= _shot["wren"].size():
		return
	if _next == int(_shot.get("ride", -1)) + 1:
		var goal := raft.near if _shot.get("far", false) else raft.far
		if raft.is_moving() or absf(raft.place().x - goal.x) > 0.1:
			return
	var way := (_corner(_next) - wren.global_position) * Vector3(1.0, 0.0, 1.0)
	if way.length() < REACHED:
		_next += 1
		_nearest = INF
		return
	wren.camera_rig.yaw = MovementMath.yaw_of(way)
	wren.input.move = Vector2(0.0, -_shot["pace"][_next - 1] if _shot.has("pace") else -1.0)
	_held = 0 if way.length() < _nearest - 0.02 else _held + 1
	_nearest = minf(_nearest, way.length())
	wren.input.jump_pressed = not _shot.has("pace") and _held > HELD and _held % PRESS_EVERY == 0


func _sea() -> HarbourSea:
	return _level.get_node("Sea")


func _point(key: String) -> Vector3:
	return NarrowsPorto.point_of(_shot[key])


func _corner(i: int) -> Vector3:
	var at: Array = _shot["wren"][i]
	return Vector3(at[0], _shot.get("from_height", 0.1), at[1])
