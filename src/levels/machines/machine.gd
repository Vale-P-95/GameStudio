## A great machine of a land: a fixed body, moving parts and one thing the interact key does
## with it (design/mechanics/macchine.md). Models from tools/blender/village_kit/machines.py,
## behaviour and pivots from machines.json.
##
## A level places it with `Machine.create(kind, key)`; `key` is unique in the land and is what
## the save remembers.
class_name Machine
extends Node3D

## Emitted when the machine has been worked; `state` is its new position.
signal used(state: int)

const DATA_PATH := "res://src/levels/machines/machines.json"
## What each surface of the models is made of (also read by the Blender builder).
const MATERIALS_PATH := "res://src/levels/machines/materials.json"
const SURFACES := "res://assets/art/environments/materials/machines/"
## Nodes a listening horn can point at.
const HINT_GROUP := &"machine_hint"
## Nodes the moon mirror shows while it is lit.
const MOON_GROUP := &"moon_hidden"
## Group of what a rest refills: the machines and whatever else has a `key`.
const GROUP := &"machine"
## How far the mirror light finds hidden things (m).
const MOON_REACH := 40.0
## Length of a pace (m), for what the horn says.
const PACE := 0.75
const PART_SEEN := 140.0
const LAYER_WORLD := 1

static var _data: Dictionary = {}
static var _matters: Dictionary[String, StandardMaterial3D] = {}
static var _dressed: Dictionary[Mesh, Mesh] = {}

var kind := ""
var key := ""
## Where a wind wagon rolls to, from where it is placed (level space, m).
var destination := Vector3.ZERO
## True if the moon is up. Levels may replace it; the default asks the day and night cycle.
var night_probe := Callable()

var _config: Dictionary = {}
var _state: MachineState
var _stores: Stores
var _station: Station
var _parts: Dictionary[String, Node3D] = {}
var _values: Dictionary[String, float] = {}
var _goals: Dictionary[String, float] = {}
var _speeds: Dictionary[String, float] = {}
var _home := Vector3.ZERO
var _light: OmniLight3D
## Stations that send for the machine from afar: [Station, position it is of use in].
var _calls: Array[Array] = []
var _speaker: AudioStreamPlayer3D
var _near := 0


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_matters.clear()
	_dressed.clear()


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	return _data


## A machine of `machine_kind`. `state` and `stores` default to the game's own.
static func create(
	machine_kind: String, machine_key: String, state: MachineState = null, stores: Stores = null
) -> Machine:
	var machine := Machine.new()
	machine.kind = machine_kind
	machine.key = machine_key
	machine.name = machine_key.validate_node_name()
	machine._config = data()[machine_kind]
	machine._state = state if state != null else GameSession.machines
	machine._stores = stores if stores != null else GameSession.stores
	return machine


## The shared material of a matter of materials.json ("stone", "brass", "glass"...).
static func matter(matter_name: String) -> StandardMaterial3D:
	if _matters.has(matter_name):
		return _matters[matter_name]
	var spec: Dictionary = (
		JSON.parse_string(FileAccess.get_file_as_string(MATERIALS_PATH))[matter_name]
	)
	var made := StandardMaterial3D.new()
	made.resource_name = "m_" + matter_name
	var gain: Array = spec["gain"]
	var tone := Color(gain[0], gain[1], gain[2]).linear_to_srgb()
	tone.a = spec.get("alpha", 1.0)
	made.albedo_color = tone
	made.vertex_color_use_as_albedo = true
	made.roughness = spec["rough"]
	made.metallic = spec["metal"]
	if spec["albedo"] != "":
		made.albedo_texture = load(SURFACES + spec["albedo"])
	if spec["normal"] != "":
		made.normal_enabled = true
		made.normal_texture = load(SURFACES + spec["normal"])
	if spec.get("two_sided", false):
		made.cull_mode = BaseMaterial3D.CULL_DISABLED
	if spec.has("alpha"):
		made.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	else:
		made.next_pass = LandDressing.ink_material()
	_matters[matter_name] = made
	return made


## `source` with the matters on the surfaces the model names; the rest stays as the kit made it.
static func _dress(source: Mesh) -> Mesh:
	if source == null:
		return null
	if not _dressed.has(source):
		var copy := source.duplicate() as Mesh
		for i in copy.get_surface_count():
			var given := copy.surface_get_material(i)
			if given != null and given.resource_name.begins_with("m_"):
				copy.surface_set_material(i, matter(given.resource_name.trim_prefix("m_")))
		_dressed[source] = copy
	return _dressed[source]


## A point of the model (x, y to the back, z up, as in machines.json) in Godot's axes.
static func to_godot(point: Array) -> Vector3:
	return KitExtras.to_godot(point)


func _ready() -> void:
	add_to_group(GROUP)
	_home = position
	_build_body()
	_build_parts()
	_build_control()
	_restore()


func _physics_process(delta: float) -> void:
	advance(delta)


## Moves the parts `delta` seconds towards where they are going.
func advance(delta: float) -> void:
	if _someone_under():
		return
	var swinging := false
	for part: String in _goals:
		if is_equal_approx(_values[part], _goals[part]):
			continue
		_values[part] = move_toward(_values[part], _goals[part], _speeds[part] * delta)
		swinging = swinging or part == "carriage"
		_pose(part)
	_swing(swinging)
	if _config["mode"] == "ride":
		_roll(delta)
	if _config["mode"] == "harvest" and is_equal_approx(_values["crank"], _goals["crank"]):
		if _goals["boom"] > 0.0:
			_move({"boom": 0.0}, _config["seconds"])


## True while any part is still on its way.
func moving() -> bool:
	for part: String in _goals:
		if not is_equal_approx(_values[part], _goals[part]):
			return true
	return _config["mode"] == "ride" and not position.is_equal_approx(_end_of(position_index()))


## The position the machine has been left in.
func position_index() -> int:
	return _state.positions.get(key, 0)


## Where the part `part` is now (degrees or metres from the modelled pose).
func value_of(part: String) -> float:
	return _values[part]


## Works the machine, as the interact key does. False if nothing happened.
func use() -> bool:
	if moving():
		return false
	var mode: String = _config["mode"]
	if mode in ["listen", "moon", "harvest"]:
		return {"listen": _listen, "moon": _turn_mirror, "harvest": _harvest}[mode].call()
	if mode == "step":
		_step()
	elif mode == "toggle" or mode == "ride":
		_go(1 - position_index())
	elif mode == "once" and position_index() == 0:
		_go(1)
	else:
		return false
	return true


## True while the load would come down on Wren: it waits until she steps out.
func _someone_under() -> bool:
	var guard: Dictionary = _config.get("guard", {})
	if guard.is_empty() or not is_inside_tree():
		return false
	var part: String = guard["part"]
	if _goals[part] >= _values[part]:
		return false
	var from := to_godot(guard["from"])
	var to := to_godot(guard["to"])
	to.y = _parts[part].position.y - 0.3
	if to.y <= from.y + 0.2:
		return false
	var box := BoxShape3D.new()
	box.size = (to - from).abs()
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = box
	query.transform = global_transform * Transform3D(Basis.IDENTITY, (from + to) * 0.5)
	query.collision_mask = Station.LAYER_PLAYER_BODY
	return not get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


func _go(state: int) -> void:
	_state.positions[key] = state
	_move(_config["states"][state], _config["seconds"])
	_station_off(_config["mode"] == "once" and state == 1)
	_offer_calls()
	if _speaker != null:
		_speaker.play()
	used.emit(state)


func _move(targets: Dictionary, seconds: float) -> void:
	for part: String in targets:
		_goals[part] = float(targets[part])
		_speeds[part] = maxf(absf(_goals[part] - _values[part]) / seconds, 0.001)


func _step() -> void:
	var count: int = _state.steps.get(key, 0) + 1
	_state.steps[key] = count
	var turns: Dictionary = _config["step"]
	var targets := {}
	for part: String in turns:
		targets[part] = float(turns[part]) * count
	_move(targets, _config["seconds"])
	if count == int(_config["steps"]):
		_give()
	used.emit(count)


## Turns the horn to the nearest thing worth hearing and says how far it is.
func _listen() -> bool:
	var aim: String = _config["aim"]
	var nearest: Node3D = null
	for node: Node3D in get_tree().get_nodes_in_group(HINT_GROUP):
		var spot := node as CollectibleSpot
		if spot != null and GameSession.collection.has(spot.id):
			continue
		if nearest == null or _distance(node) < _distance(nearest):
			nearest = node
	var spin: Dictionary = _config["spin"]
	var targets := {}
	for part: String in spin:
		targets[part] = _values[part] + float(spin[part])
	if nearest != null:
		var local := to_local(nearest.global_position)
		var bearing := rad_to_deg(atan2(local.x, local.z))
		targets[aim] = _values[aim] + wrapf(bearing - _values[aim], -180.0, 180.0)
	_move(targets, _config["seconds"])
	if nearest == null:
		_say(_config["nothing"])
	else:
		_say(_config["found"], {"n": roundi(_distance(nearest) / PACE)})
	used.emit(0)
	return true


func _distance(node: Node3D) -> float:
	return global_position.distance_to(node.global_position)


func _turn_mirror() -> bool:
	if position_index() == 0 and not _is_night():
		_say(_config["nothing"])
		return false
	_go(1 - position_index())
	_shine()
	if position_index() == 1:
		_say(_config["found"])
	return true


func _is_night() -> bool:
	if night_probe.is_valid():
		return night_probe.call()
	for node in get_tree().root.find_children("*", "Node", true, false):
		if node is DayNightCycle:
			return DayNightCycle.night_amount(node.time_of_day) > 0.5
	return false


func _shine() -> void:
	var lit := position_index() == 1
	_light.visible = lit
	for node: Node3D in get_tree().get_nodes_in_group(MOON_GROUP):
		if _distance(node) <= MOON_REACH:
			node.visible = lit


func _harvest() -> bool:
	if _state.spent.has(key):
		_say(_config["nothing"])
		return false
	_state.spent[key] = true
	_values["crank"] = 0.0
	_move(_config["states"][1], _config["seconds"])
	_give()
	used.emit(1)
	return true


func _give() -> void:
	var gives: Dictionary = _config["gives"]
	_stores.add_material(StringName(gives["material"]), int(gives["count"]))
	_say(_config["found"])


func _say(line: String, values := {}) -> void:
	Events.margin_note_requested.emit(tr(line).format(values))


func _restore() -> void:
	var states: Array = _config["states"]
	var at: Dictionary = states[mini(position_index(), states.size() - 1)]
	if _config["mode"] == "harvest" or _config["mode"] == "rest":
		at = states[0]
	for part: String in at:
		_values[part] = float(at[part])
		_goals[part] = float(at[part])
		_pose(part)
	if _config["mode"] == "step":
		var turns: Dictionary = _config["step"]
		for part: String in turns:
			_values[part] = float(turns[part]) * int(_state.steps.get(key, 0))
			_goals[part] = _values[part]
			_pose(part)
	if _config["mode"] == "ride":
		position = _end_of(position_index())
	if _config["mode"] == "moon":
		_shine.call_deferred()
	_offer_calls()
	_station_off(_config["mode"] == "once" and position_index() == 1)


func _end_of(state: int) -> Vector3:
	return _home + destination if state == 1 else _home


func _roll(delta: float) -> void:
	var target := _end_of(position_index())
	if position.is_equal_approx(target):
		if _goals["sail"] != 0.0:
			_move(_config["states"][0], _config["seconds"])
		return
	var next := position.move_toward(target, float(_config["speed"]) * delta)
	var run := position.distance_to(next) * signf((basis.inverse() * (next - position)).x)
	position = next
	var turn := rad_to_deg(run / float(_config["wheel_radius"]))
	for i in range(1, 5):
		var wheel := "wheel%d" % i
		_values[wheel] = _values.get(wheel, 0.0) + turn
		_goals[wheel] = _values[wheel]
		_pose(wheel)


## The brush sweeps while the carriage runs.
func _swing(running: bool) -> void:
	var swings: Dictionary = _config.get("swing", {})
	for part: String in swings:
		var angle := sin(_values["carriage"] * 4.0) * float(swings[part]) if running else 0.0
		if not is_equal_approx(_values[part], angle):
			_values[part] = angle
			_goals[part] = angle
			_pose(part)


func _pose(part: String) -> void:
	var node := _parts[part]
	var spec: Dictionary = _config["parts"][part]
	var axis := Vector3.RIGHT
	if spec["axis"] == "y":
		axis = Vector3.FORWARD
	elif spec["axis"] == "z":
		axis = Vector3.UP
	var base := to_godot(spec["pos"])
	if spec["move"] == "slide":
		node.position = base + axis * _values[part]
	elif spec["move"] == "stretch":
		# A rope that hangs from `pos`, `long` metres of it: hauling in shortens it.
		node.position = base
		node.scale.y = maxf(1.0 - _values[part] / float(spec["long"]), 0.01)
	else:
		node.position = base
		node.basis = Basis(axis, deg_to_rad(_values[part]))


func _build_body() -> void:
	var body := AnimatableBody3D.new()
	body.name = "Body"
	body.sync_to_physics = false
	body.collision_layer = LAYER_WORLD
	body.collision_mask = 0
	for pair: Array in KitLibrary.shapes(kind):
		var shape := CollisionShape3D.new()
		shape.shape = pair[0]
		shape.transform = pair[1]
		body.add_child(shape)
	KitExtras.add(body, kind)
	add_child(body)
	for level in KitLibrary.LOD_SUFFIXES.size():
		var shown := MeshInstance3D.new()
		shown.name = "Lod%d" % level
		shown.mesh = _dress(KitLibrary.mesh(kind, level))
		shown.visibility_range_begin = [0.0, 30.0, 80.0][level]
		shown.visibility_range_end = [30.0, 80.0, 300.0][level]
		add_child(shown)


func _build_parts() -> void:
	var specs: Dictionary = _config["parts"]
	var solids: Dictionary = _config.get("solid", {})
	for part: String in specs:
		var node := Node3D.new()
		node.name = part
		_parts[part] = node
		_values[part] = 0.0
		_goals[part] = 0.0
		_speeds[part] = 1.0
		var shown := MeshInstance3D.new()
		shown.mesh = _dress(KitLibrary.mesh("%s_part_%s" % [kind, part], 0, kind))
		shown.visibility_range_end = PART_SEEN
		node.add_child(shown)
		if solids.has(part):
			node.add_child(_solid(solids[part]))
	for part: String in specs:
		var parent: Node3D = _parts.get(specs[part].get("on", ""), self)
		parent.add_child(_parts[part])
		_pose(part)


func _solid(boxes: Array) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.name = "Solid"
	body.sync_to_physics = false
	body.collision_layer = LAYER_WORLD
	body.collision_mask = 0
	for pair: Array in boxes:
		var from := to_godot(pair[0])
		var to := to_godot(pair[1])
		var box := BoxShape3D.new()
		box.size = (to - from).abs()
		var shape := CollisionShape3D.new()
		shape.shape = box
		shape.position = (from + to) * 0.5
		body.add_child(shape)
	return body


func _build_control() -> void:
	var at := to_godot(_config["control"])
	var radius := float(_config["radius"])
	if _config["mode"] == "rest":
		_build_refuge(at, radius)
		return
	_station = Station.create(_config["prompt"], radius)
	_station.position = at
	_station.used.connect(func(_player: Node3D) -> void: use())
	# A control may ride on a part (the platform of a hoist): `control` is then from its pivot.
	var holder: Node3D = _parts.get(_config.get("control_on", ""), self)
	holder.add_child(_station)
	_build_calls()
	if _config.has("sound"):
		_speaker = AudioStreamPlayer3D.new()
		_speaker.stream = load(_config["sound"])
		_speaker.bus = &"SFX"
		_speaker.unit_size = 6.0
		_speaker.max_distance = 40.0
		_speaker.position = at
		add_child(_speaker)
	if _config["mode"] == "moon":
		_light = OmniLight3D.new()
		_light.position = to_godot(_config["light"])
		_light.light_color = Color(0.72, 0.82, 1.0)
		_light.light_energy = 2.5
		_light.omni_range = 18.0
		_light.visible = false
		add_child(_light)


## The places from which the machine is sent for: each one speaks only while the machine is away.
func _build_calls() -> void:
	for spec: Dictionary in _config.get("calls", []):
		var call_point := Station.create(spec["prompt"], float(spec["radius"]))
		call_point.name = "Call%d" % _calls.size()
		call_point.position = to_godot(spec["at"])
		call_point.used.connect(func(_player: Node3D) -> void: use())
		add_child(call_point)
		_calls.append([call_point, int(spec["when"])])


func _offer_calls() -> void:
	for pair: Array in _calls:
		var wanted: bool = position_index() == pair[1]
		(pair[0] as Station).visible = wanted
		(pair[0] as Station).set_process_unhandled_input(wanted)


## The sledge house is a rest point like any other: its door opens to whoever comes near.
func _build_refuge(at: Vector3, radius: float) -> void:
	var area := Area3D.new()
	area.name = "Refuge"
	area.collision_layer = 0
	area.collision_mask = Station.LAYER_PLAYER_BODY
	area.position = at
	area.set_meta("poi_id", _config["refuge_id"])
	area.add_to_group("rest_point")
	var shape := SphereShape3D.new()
	shape.radius = radius
	var collider := CollisionShape3D.new()
	collider.shape = shape
	area.add_child(collider)
	area.body_entered.connect(_on_visitor.bind(1))
	area.body_exited.connect(_on_visitor.bind(-1))
	add_child(area)


func _on_visitor(body: Node3D, step: int) -> void:
	if not body.is_in_group(&"player"):
		return
	_near = maxi(_near + step, 0)
	_move(_config["states"][1 if _near > 0 else 0], _config["seconds"])


func _station_off(off: bool) -> void:
	if _station != null:
		_station.visible = not off
		_station.set_process_unhandled_input(not off)
