## HeavyAir (`../flusso/`) on a real land: gives it the ground of AirGround, starts it from the
## fog this hour should already have, and drives it every frame with the wind of the game.
extends RefCounted

const Ground := preload("ground_top.gd")
const MOST_BODIES := 16
const CREATURES := &"creature_spawn"

## The HeavyAir: whoever draws reads its maps and `windows()`.
var air: RefCounted
## Linear and repeating, as its maps want to be read.
var sampler: RID

var _ground: Ground
var _spec: Dictionary = {}
var _rd: RenderingDevice
var _moved := true
var _warm := 0


## Makes HeavyAir from its script. False when a shader of it does not compile.
func setup(script: GDScript, ground: Ground, spec: Dictionary, state: Dictionary) -> bool:
	_ground = ground
	_spec = spec
	air = script.new()
	var numbers: Resource = air.get("settings")
	for key: String in spec["numbers"]:
		numbers.set(key, spec["numbers"][key])
	_rd = RenderingServer.get_rendering_device()
	if not air.call("setup", _rd):
		return false
	var linear := RDSamplerState.new()
	linear.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	linear.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	linear.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	linear.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	linear.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	sampler = _rd.sampler_create(linear)
	_ground.moved.connect(_on_moved)
	_send_ground()
	air.call("follow", ground.eye())
	_lay_fog(float(state["mist"]["amount"]))
	_warm = int(spec["warm_frames"])
	return true


## One frame of the game. `state` is the last reading of `AirSettings.read`.
func drive(world: Node, delta: float, state: Dictionary) -> void:
	if _moved:
		_send_ground()
	var wind: Vector2 = state["wind"] * float(state["wind_in_forest"])
	var night := float(state["mist"]["night"])
	if _warm > 0:
		# The even fog of the start runs down to the hollows, a few steps in each frame.
		_warm -= 1
		air.call("conditions", wind, night)
		for level in 2:
			air.call("advance", level, int(_spec["warm_steps"]))
	air.call("drive", _ground.eye(), delta, wind, night, _bodies(world))


## Frees all it made on the card.
func release() -> void:
	if air != null:
		air.call("release")
	if sampler.is_valid():
		_rd.free_rid(sampler)
		sampler = RID()


func _on_moved(_far: bool, _cells: Vector2i) -> void:
	_moved = true


func _send_ground() -> void:
	_moved = false
	var windows: Array[Vector4] = []
	for far: bool in [false, true]:
		var window := _ground.window(far)
		windows.append(Vector4(window.x, window.y, window.w, window.z / window.w))
	var near := _ground.device_texture(_ground.near_flow)
	var wide := _ground.device_texture(_ground.far_flow)
	air.call("set_ground", near, windows[0], wide, windows[1])


## The fog the night has already made, even everywhere: a real one takes a quarter of an hour.
func _lay_fog(amount: float) -> void:
	var numbers: Resource = air.get("settings")
	var thick := float(numbers.get("cool_depth")) * amount
	var water := float(numbers.get("water_thin")) + float(numbers.get("water_deep")) * thick
	water = minf(water, float(numbers.get("water_most"))) * thick
	var side := int(air.get_script().get_script_constant_map()["SIDE"])
	var pair := PackedFloat32Array([thick, water])
	var layer := PackedFloat32Array()
	while layer.size() < side * side * 2:
		layer.append_array(pair)
		pair = layer.duplicate()
	layer.resize(side * side * 2)
	for level in 2:
		air.call("set_layer", level, layer)


## Who walks opens the fog: Wren and the creatures of the land.
func _bodies(world: Node) -> PackedVector4Array:
	var out := PackedVector4Array()
	var size: Array = _spec["body"]
	var walkers: Array[Node] = world.get_tree().get_nodes_in_group(CREATURES)
	if world.get("player") is CharacterBody3D:
		walkers.push_front(world.get("player"))
	for walker in walkers:
		var body := walker as CharacterBody3D
		if body == null or out.size() >= MOST_BODIES * 2:
			continue
		var at := body.global_position
		if at.distance_to(_ground.eye()) < float(_spec["body_reach_m"]):
			out.append(Vector4(at.x, at.y, at.z, float(size[0])))
			out.append(Vector4(body.velocity.x, body.velocity.z, float(size[1]), 0.0))
	return out
