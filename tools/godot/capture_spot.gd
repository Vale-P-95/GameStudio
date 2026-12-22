## Films one node of a level from close along a camera path, to judge a character in place.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --write-movie out/spot.avi --quit-after 900 \
##     -s res://tools/godot/capture_spot.gd -- <scene> <node> <hour> <path> [calls] [exposure] [far]
## <node> is a path from the scene root. <path> is a list of camera keys
## "second:x,y,z:x,y,z:fov" split by "/": place and aim in metres in the space of the node,
## eased from key to key. <calls> is a comma list of second:method, called on the node.
## <far> cuts the picture off at that distance, for slow software renderers; Wren is left out.
## Seconds follow the clock of the game, so --fixed-fps 30 or 60 give the same film.
## The first WARMUP frames settle the level: cut them when encoding. The HUD is hidden.
extends SceneTree

const WARMUP := 60

var _args: PackedStringArray
var _scene: Node
var _target: Node3D
var _camera: Camera3D
var _keys: Array[Array] = []
var _calls: Dictionary[float, String] = {}
var _frame := 0
var _second := 0.0


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	for entry in _args[3].split("/", false):
		var part := entry.split(":")
		_keys.append([float(part[0]), _vector(part[1]), _vector(part[2]), float(part[3])])
	if _args.size() > 4:
		for entry in _args[4].split(",", false):
			var pair := entry.split(":")
			_calls[float(pair[0])] = pair[1]
	_scene = (load(_args[0]) as PackedScene).instantiate()
	_scene.set("with_player", false)
	root.add_child.call_deferred(_scene)


func _process(delta: float) -> bool:
	if _target == null:
		_target = _scene.get_node_or_null(_args[1]) as Node3D
		if _target == null:
			return false
		_camera = Camera3D.new()
		_camera.near = 0.02
		_camera.far = float(_args[6]) if _args.size() > 6 else 4000.0
		root.add_child(_camera)
	_frame += 1
	for layer in root.find_children("*", "CanvasLayer", true, false):
		layer.set("visible", false)
	if _frame < WARMUP:
		_hold_hour(float(_args[2]))
	else:
		_second += delta
	for moment: float in _calls.keys():
		if _second >= moment:
			_target.call(_calls[moment])
			_calls.erase(moment)
	_place(_second)
	return false


func _place(second: float) -> void:
	var after := 0
	while after < _keys.size() - 1 and _keys[after][0] < second:
		after += 1
	var to := _keys[after]
	var from := _keys[maxi(after - 1, 0)]
	var weight := clampf(inverse_lerp(from[0], to[0], second), 0.0, 1.0) if to != from else 1.0
	weight = smoothstep(0.0, 1.0, weight)
	var place := _target.to_global((from[1] as Vector3).lerp(to[1], weight))
	var aim := _target.to_global((from[2] as Vector3).lerp(to[2], weight))
	_camera.fov = lerpf(from[3], to[3], weight)
	_camera.look_at_from_position(place, aim)
	_camera.make_current()


func _hold_hour(hour: float) -> void:
	for node in root.find_children("*", "DayNightCycle", true, false):
		node.set("day_minutes", 0.0)
		if _args.size() > 5:
			node.set("exposure_high_sun", float(_args[5]))
			node.set("exposure_low_sun", float(_args[5]))
		node.set("holding", false)
		node.set("time_of_day", hour)
		node.call("apply")


func _vector(text: String) -> Vector3:
	var part := text.split(",")
	return Vector3(float(part[0]), float(part[1]), float(part[2]))
