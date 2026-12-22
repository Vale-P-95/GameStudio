## A furnished interior of Hollow Plains: model, collision, lights and ways out, all read from
## interiors.json (written by tools/blender/hollow_plains_interiors.py).
## Every floor is its own room. A way out is an Area3D: this node only reports that a body is
## standing on it (exit_entered / exit_left), the level decides whether to ask for a key press,
## fade and swap room. The arrival point in the next room comes from arrival().
class_name InteriorRoom
extends Node3D

## A body stepped on the way out that leads to `target` (a room id, or &"outside").
signal exit_entered(target: StringName, body: Node3D)
## The body left that way out.
signal exit_left(target: StringName, body: Node3D)

const ASSET_DIR := "res://assets/art/3d/environments/hollow_plains/interiors"
const DATA_PATH := ASSET_DIR + "/interiors.json"
const OUTSIDE := &"outside"
## Groups of the model hidden by set_cutaway(), by camera side ("front" or "corner").
const CUTAWAY := {
	"front": ["WallFront", "Ceiling"],
	"corner": ["WallFront", "WallRight", "Ceiling"],
}

## Room built on _ready(). Leave empty to call build() by hand.
@export var room_id: StringName
## Adds the soft interior WorldEnvironment and fill light. Turn off when the level has its own.
@export var with_environment := true
## Lights that cast shadows, counted from the first in the data (the main one of the room).
@export_range(0, 8) var shadow_lights := 2
## How much the fires flicker (share of their energy).
@export_range(0.0, 0.5) var flicker_amount := 0.12
## Speed of the flicker (noise units per second).
@export var flicker_speed := 9.0
## Size of the area of a way out (m).
@export var exit_size := Vector3(1.1, 2.0, 1.1)

var _data: Dictionary = {}
var _model: Node3D
var _fires: Array[OmniLight3D] = []
var _noise := FastNoiseLite.new()
var _time := 0.0


func _ready() -> void:
	if room_id != &"" and _data.is_empty():
		build(room_id, load_data())


func _process(delta: float) -> void:
	_time += delta * flicker_speed
	for i in _fires.size():
		var base: float = _fires[i].get_meta(&"base_energy")
		_fires[i].light_energy = (
			base * (1.0 + flicker_amount * _noise.get_noise_2d(_time, i * 50.0))
		)


## Reads the interiors file. Returns an empty Dictionary when it is missing or not valid.
static func load_data(path: String = DATA_PATH) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


## Ids of the rooms in `data`.
static func room_ids(data: Dictionary) -> Array[StringName]:
	var ids: Array[StringName] = []
	for id: String in data.get("rooms", {}):
		ids.append(StringName(id))
	return ids


## Problems of the links between rooms: unknown targets, one-way links, exits that cannot be
## reached on foot. Empty when the data is sound.
static func validate(data: Dictionary) -> Array[String]:
	var problems: Array[String] = []
	var rooms: Dictionary = data.get("rooms", {})
	for id: String in rooms:
		for exit: Dictionary in rooms[id]["exits"]:
			var to: String = exit["to"]
			if not exit.has("arrive"):
				problems.append("%s -> %s: cannot be reached" % [id, to])
			if to == String(OUTSIDE):
				continue
			if not rooms.has(to):
				problems.append("%s -> %s: unknown room" % [id, to])
			elif not rooms[to]["exits"].any(func(e: Dictionary) -> bool: return e["to"] == id):
				problems.append("%s -> %s: no way back" % [id, to])
	return problems


## Gives the shared interior materials to every mesh under `node`. Works on rooms and on the
## single pieces of interiors/furniture.
static func dress(node: Node) -> void:
	var kit := load(ASSET_DIR + "/interior_kit.tres") as Material
	var foliage := load(ASSET_DIR + "/interior_foliage.tres") as Material
	var glow := load(ASSET_DIR + "/interior_glow.tres") as Material
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(i)
			var label := source.resource_name if source != null else ""
			var picked := kit
			if label.contains("Glow"):
				picked = glow
			elif label.contains("Grass"):
				picked = foliage
			mesh.set_surface_override_material(i, picked)


## Builds the room `id` from `data`. Returns false when the room or its model is missing.
func build(id: StringName, data: Dictionary) -> bool:
	var room: Dictionary = data.get("rooms", {}).get(String(id), {})
	var scene := _load_scene("%s/%s/%s.glb" % [ASSET_DIR, id, id])
	if room.is_empty() or scene == null:
		push_error("InteriorRoom: room '%s' not found" % id)
		return false
	room_id = id
	_data = room
	_model = scene.instantiate() as Node3D
	_model.name = "Model"
	add_child(_model)
	dress(_model)
	var collision := _load_scene("%s/%s/%s_collision.glb" % [ASSET_DIR, id, id])
	if collision != null:
		var body := collision.instantiate()
		body.name = "Collision"
		add_child(body)
	var look: Dictionary = data.get("look", {})
	_add_lights(room["lights"], look)
	for exit: Dictionary in room["exits"]:
		_add_exit(exit)
	if with_environment and not look.is_empty():
		_add_environment(look)
	return true


## Where a body appears when it comes in from `from` (a room id or &"outside"), looking into the
## room. Unknown origins get the default entry point.
func arrival(from: StringName = OUTSIDE) -> Transform3D:
	var spot := _vector(_data.get("spawn", [0, 0, 0]))
	var look := Vector3(-spot.x, 0.0, -spot.z)
	for exit: Dictionary in _data.get("exits", []):
		if exit["to"] == String(from) and exit.has("arrive"):
			spot = _vector(exit["arrive"])
			look = spot - _vector(exit["at"])
			look.y = 0.0
			break
	if look.length() < 0.01:
		look = Vector3.FORWARD
	return Transform3D(Basis.looking_at(look.normalized()), spot)


## Hides the walls and the ceiling on the camera side, for a camera outside the room.
func set_cutaway(enabled: bool) -> void:
	if _model == null:
		return
	for group: String in CUTAWAY[_data.get("cam", "front")]:
		var part := _model.find_child(group, true, false) as Node3D
		if part != null:
			part.visible = not enabled


func _add_lights(lights: Array, look: Dictionary) -> void:
	for i in lights.size():
		var entry: Dictionary = lights[i]
		var light := OmniLight3D.new()
		light.name = "Light%d" % i
		light.position = _vector(entry["pos"])
		light.light_color = Color(String(entry["color"]))
		light.light_energy = float(entry["energy"]) * float(look.get("light_gain", 1.0))
		light.omni_range = float(entry["range"]) * float(look.get("range_gain", 1.0))
		light.omni_attenuation = 1.2
		light.shadow_enabled = i < shadow_lights
		light.shadow_blur = 1.6
		light.set_meta(&"base_energy", light.light_energy)
		add_child(light)
		if entry.get("flicker", false):
			_fires.append(light)


func _add_exit(exit: Dictionary) -> void:
	var target := StringName(String(exit["to"]))
	var area := Area3D.new()
	area.name = "Exit_%s" % target
	area.position = _vector(exit["at"]) + Vector3.UP * exit_size.y * 0.5
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = exit_size
	shape.shape = box
	area.add_child(shape)
	area.body_entered.connect(func(body: Node3D) -> void: exit_entered.emit(target, body))
	area.body_exited.connect(func(body: Node3D) -> void: exit_left.emit(target, body))
	add_child(area)


func _add_environment(look: Dictionary) -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(String(look["background"]))
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(String(look["ambient"]))
	env.ambient_light_energy = float(look["ambient_energy"])
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_hdr_threshold = 1.2
	var world := WorldEnvironment.new()
	world.name = "Environment"
	world.environment = env
	add_child(world)
	var fill := DirectionalLight3D.new()
	fill.name = "Fill"
	fill.rotation_degrees = _vector(look["sun"]["rotation"])
	fill.light_color = Color(String(look["sun"]["color"]))
	fill.light_energy = float(look["sun"]["energy"])
	add_child(fill)


func _load_scene(path: String) -> PackedScene:
	return load(path) as PackedScene if ResourceLoader.exists(path) else null


func _vector(value: Array) -> Vector3:
	return Vector3(float(value[0]), float(value[1]), float(value[2]))
