## Films boat, raft and landings with the tide, in the real harbour: a still camera while the sea
## goes from one height to another, or Wren walking and riding the raft.
##
##   godot --path . --fixed-fps 24 --resolution 960x540 --write-movie out.avi \
##     res://tools/godot/harbour_tide_film.tscn -- <shots.json> <shot> [still]
##
## A shot: {"light": "narrows_dusk", "eye": [x,y,z], "at": [x,y,z], "fov": 50, "seconds": 8,
## "sea": [from, to], "wren": [[x,z],...], "ride": 2, "far": true}. "ride": after that corner of hers
## she waits for the raft to take her over; "far": the raft begins at the beach. With "still" it
## saves two pictures, at the first and at the last height of the sea, and ends.
extends Node3D

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const REACHED := 0.35
## Frames before the picture counts: the lights and the shadows settle.
const SETTLES := 12
const HELD := 12
const PRESS_EVERY := 9

var _level: NarrowsZone
var _shot: Dictionary
var _next := 1
var _frame := 0
var _held := 0
var _nearest := INF
var _still := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var shots: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	_shot = shots[args[1]]
	_still = args[2] if args.size() > 2 else ""
	_level = LEVEL.instantiate()
	_level.with_tide = true
	add_child(_level)
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	get_viewport().msaa_3d = Viewport.MSAA_4X
	_level.show_light(_shot["light"])
	_sea().level = _shot["sea"][0]
	var eye := Camera3D.new()
	eye.fov = _shot.get("fov", 50.0)
	add_child(eye)
	eye.look_at_from_position(_point("eye"), _point("at"))
	eye.make_current()
	_level.player.read_device_input = false
	_level.carriers[1].freed = true
	_level.carriers[1]._along = 1.0 if _shot.get("far", false) else 0.0
	if _shot.has("wren"):
		_level._put(_corner(0), MovementMath.yaw_of(_corner(1) - _corner(0)))


func _physics_process(_delta: float) -> void:
	_frame += 1
	var ticks := float(Engine.physics_ticks_per_second)
	var share := clampf((_frame / ticks - 0.8) / (float(_shot["seconds"]) - 1.6), 0.0, 1.0)
	if _still == "":
		_sea().level = lerpf(_shot["sea"][0], _shot["sea"][1], smoothstep(0.0, 1.0, share))
		if _frame / ticks >= float(_shot["seconds"]):
			get_tree().quit()
	if _shot.has("wren"):
		_step()


func _process(_delta: float) -> void:
	if _still == "" or Engine.get_process_frames() % SETTLES != SETTLES - 1:
		return
	var second := Engine.get_process_frames() > SETTLES
	get_viewport().get_texture().get_image().save_png("%s_%d.png" % [_still, int(second)])
	_sea().level = _shot["sea"][1]
	if second:
		get_tree().quit()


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
	wren.input.move = Vector2(0.0, -1.0)
	_held = 0 if way.length() < _nearest - 0.02 else _held + 1
	_nearest = minf(_nearest, way.length())
	wren.input.jump_pressed = _held > HELD and _held % PRESS_EVERY == 0


func _sea() -> HarbourSea:
	return _level.get_node("Sea")


func _point(key: String) -> Vector3:
	return NarrowsPorto.point_of(_shot[key])


func _corner(i: int) -> Vector3:
	var at: Array = _shot["wren"][i]
	return Vector3(at[0], _shot.get("from_height", 0.1), at[1])
