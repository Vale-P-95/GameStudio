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
const PROPS_PATH := ASSET_DIR + "/props.json"
const OUTSIDE := &"outside"
## Physics layers "world" and "interactable" (project settings).
const WORLD_LAYER := 1
const PROP_LAYER := 32
## Hanging lamps draw on this layer: the light born at their flames skips them, so it neither burns
## a white spot under the wheel nor throws its shadow all over the room.
const LAMP_RENDER_LAYER := 1 << 9
## Same value as bounce_energy in interior_kit.gdshader.
const BOUNCE_ENERGY := 1.55
## Depth of the unseen slabs of "ramps" (m).
const RAMP_THICKNESS := 0.25
## Groups of the model hidden by set_cutaway(), by camera side ("front" or "corner").
const CUT_WALL_DEPTH := 0.4
const CUTAWAY := {
	"front": ["WallFront", "Ceiling", "Lamps"],
	"corner": ["WallFront", "WallRight", "Ceiling", "Lamps"],
}

## Rooms paved with stone or tiles: a part of the id is enough.
const STONE_FLOORS: Array[String] = [
	"cellar",
	"undercroft",
	"smithy",
	"bell_base",
	"ev_gate_room",
	"windmill_base",
	"ev_water_mill",
	"ev_tea_shop",
	"paper_shop",
]
## Share of the highlight a lamp leaves: more than this and waxed boards look wet.
const LAMP_SHINE := 0.35
## The light of the rooms of each land, one file a land: {"land": {...}, "rooms": {id: {...}}}.
## A room takes the values of its land, then its own. A missing value leaves the room as Blender
## baked it:
## - `fire`: strength of flames and lanterns, direct and bounced; `lamp_day`: the share of the
##   lanterns that is left at midday, when the windows do the work (hearths burn on);
## - `day`: strength of the daylight that bounces in the room; `beam`: of the patch and the ribbon
##   of light under every window; `beam_color`: tint of both; `slope`: how steeply they fall;
## - `shade`: colour of the air in the corners that neither fire nor windows reach, and
##   `shade_level`: how much of it there is (0.05 is a hint, 0.2 a blue room);
## - `exposure`: of the whole picture; `grade`: see LandGrade (of the land only: one table each);
## - `lights`: {"2": {"energy": 1.5, "color": "#..", "range": 1.2}}, factors on one light of the
##   data and a new colour for it.
const MOOD_DIR := "res://src/levels/interiors/data/light"
## Fall of the light from a window: metres down for each metre in.
const BEAM_SLOPE := 0.72
## The ribbon in the air grows less than the patch on the floor when `beam` goes up: the sun of the
## plates draws clean shapes on the boards, it does not fill the room with haze.
const RIBBON_SHARE := 0.6
## An opening on the floor (m) in the very middle of the room is a window whose place the data has
## lost (paper_loft, nr_tide_tower): it gets no beam.
const LOWEST_SILL := 0.1
## Longest beam in the air (m), how much wider than the pane its box is, and the twelve triangles of
## the box: bits 1, 2 and 4 of a corner are its side across, over and along the beam.
const SHAFT_LENGTH := 4.2
const SHAFT_SPREAD := 1.3
const SHAFT_BOX: Array[int] = [
	0,
	2,
	1,
	1,
	2,
	3,
	4,
	5,
	6,
	5,
	7,
	6,
	0,
	1,
	4,
	1,
	5,
	4,
	2,
	6,
	3,
	3,
	6,
	7,
	0,
	4,
	2,
	2,
	4,
	6,
	1,
	3,
	5,
	3,
	7,
	5
]
## What is seen from the windows: name of the light data of a land -> layer of interior_views.png
## and height of the horizon in that painting, from the top. VIEW_LIGHT: how bright it is at midday.
const VIEW_LIGHT := 1.2
const VIEWS := {
	"hollow_plains": [0, 0.42],
	"stillmere": [1, 0.55],
	"cedar_deep": [2, 0.72],
	"eight_vales": [3, 0.45],
	"narrows": [4, 0.40],
	"floe": [5, 0.42],
	"scrivenhold": [6, 0.40],
}
## The colour tables of the lands visited so far: a table takes a tenth of a second.
static var _grades: Dictionary[String, ImageTexture3D] = {}
## The glass of the lands visited so far, each with its own landscape behind.
static var _panes: Dictionary[String, ShaderMaterial] = {}

## Room built on _ready(). Leave empty to call build() by hand.
@export var room_id: StringName
## Adds the soft interior WorldEnvironment and fill light. Turn off when the level has its own.
@export var with_environment := true
## Lights that cast shadows, counted from the first in the data (the main one of the room).
@export_range(0, 8) var shadow_lights := 4
## How much candles and lanterns waver (share of their energy). Hearths follow their own flames.
@export_range(0.0, 0.5) var flicker_amount := 0.10
## Strength of the daylight from the windows: 1 = midday, 0 = none. Change it with set_daylight().
@export_range(0.0, 2.0) var daylight := 1.0
## Colour of the daylight. Change it with set_daylight().
@export var daylight_color := Color("e3ecff")
## Dust motes floating in the room. 0 turns them off.
@export_range(0, 400) var dust_motes := 120
## Size of the area of a way out (m).
@export var exit_size := Vector3(1.1, 2.0, 1.1)

var _data: Dictionary = {}
var _mood: Dictionary = {}
## What the hour leaves of the lanterns, and of all the bounced firelight with the mood on top.
var _lamp_level := 1.0
var _fire_level := 1.0
var _model: Node3D
var _candles: Array[OmniLight3D] = []
var _hearths: Array[HearthFire] = []
## Light -> the hearth it belongs to.
var _hearth_lights: Dictionary[OmniLight3D, HearthFire] = {}
var _glowing: Array[MeshInstance3D] = []
var _day_lights: Array[SpotLight3D] = []
var _shafts: MeshInstance3D
var _environment: Environment
var _time := 0.0


func _ready() -> void:
	if room_id != &"" and _data.is_empty():
		build(room_id, load_data())


func _process(delta: float) -> void:
	_time += delta
	for i in _candles.size():
		var light := _candles[i]
		var slow := FlickerLight.value_noise(_time * 1.1, i * 17 + 3) - 0.5
		var quick := FlickerLight.value_noise(_time * 6.0, i * 17 + 9) - 0.5
		var base: float = light.get_meta(&"base_energy")
		light.light_energy = (
			_lamp_level * base * (1.0 + flicker_amount * (slow * 1.2 + quick * 0.8))
		)
	for light: OmniLight3D in _hearth_lights:
		var hearth := _hearth_lights[light]
		light.light_energy = float(light.get_meta(&"base_energy")) * hearth.level
		light.position = (
			(light.get_meta(&"base_position") as Vector3)
			+ HearthFire.sway_at(_time, hearth.noise_seed)
		)
	if not _hearths.is_empty():
		# The bounced firelight on walls and ceiling breathes with the flames, a little less.
		var level := lerpf(1.0, _hearths[0].level, 0.6) * _fire_level
		# A prop Wren takes is freed: it leaves the list with it.
		for i in range(_glowing.size() - 1, -1, -1):
			if is_instance_valid(_glowing[i]):
				_glowing[i].set_instance_shader_parameter(&"fire_level", level)
			else:
				_glowing.remove_at(i)


## Reads the interiors file. Returns an empty Dictionary when it is missing or not valid.
static func load_data(path: String = DATA_PATH) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


## The light of a room (see MOOD_DIR): the values of its land under its own; empty if no land
## lists it.
static func mood_of(id: StringName) -> Dictionary:
	for file in ResourceLoader.list_directory(MOOD_DIR):
		if file.get_extension() != "json":
			continue
		var land := load_data(MOOD_DIR.path_join(file))
		var rooms: Dictionary = land.get("rooms", {})
		if rooms.has(String(id)):
			var mood := (land.get("land", {}) as Dictionary).merged(rooms[String(id)], true)
			mood["view"] = file.get_basename()
			return mood
	return {}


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
			if is_way_out(to):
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
	# The camera is kept out of walls and ceilings; what it may pass through dissolves before it.
	var near := load(ASSET_DIR + "/interior_kit_near.tres") as Material
	var foliage := load(ASSET_DIR + "/interior_foliage.tres") as Material
	var glow := load(ASSET_DIR + "/interior_glow.tres") as Material
	var window := load(ASSET_DIR + "/interior_window.tres") as Material
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var part := String(mesh.name)
		var solid := part.begins_with("Wall") or part.begins_with("Ceiling")
		for i in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(i)
			var label := source.resource_name if source != null else ""
			var picked := kit if solid else near
			if label.contains("Window"):
				picked = window
			elif label.contains("Glow"):
				picked = glow
			elif label.contains("Grass"):
				picked = foliage
			mesh.set_surface_override_material(i, picked)


## Puts the landscape of `land` (see VIEWS) behind the windows of `node`, already dressed. `day` is
## how much the light data lifts the daylight on the walls: the land outside does not need it.
static func _open_view(node: Node, land: String, day: float) -> void:
	var glass := load(ASSET_DIR + "/interior_window.tres") as ShaderMaterial
	var key := "%s %.2f" % [land, day]
	if not _panes.has(key):
		var view: Array = VIEWS.get(land, VIEWS["hollow_plains"])
		var pane := glass.duplicate() as ShaderMaterial
		pane.set_shader_parameter(&"land", view[0])
		pane.set_shader_parameter(&"horizon", view[1])
		pane.set_shader_parameter(&"energy", VIEW_LIGHT / maxf(day, 0.1))
		_panes[key] = pane
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			if mesh.get_surface_override_material(i) == glass:
				mesh.set_surface_override_material(i, _panes[key])


## Builds the room `id` from `data`. Returns false when the room or its model is missing.
func build(id: StringName, data: Dictionary) -> bool:
	var room: Dictionary = data.get("rooms", {}).get(String(id), {})
	var scene := _load_scene("%s/%s/%s.glb" % [ASSET_DIR, id, id])
	if room.is_empty() or scene == null:
		push_error("InteriorRoom: room '%s' not found" % id)
		return false
	room_id = id
	_data = room
	_mood = mood_of(id)
	_model = scene.instantiate() as Node3D
	_model.name = "Model"
	add_child(_model)
	dress(_model)
	_open_view(_model, String(_mood.get("view", "hollow_plains")), float(_mood.get("day", 1.0)))
	var lamps := _model.find_child("Lamps", true, false) as VisualInstance3D
	if lamps != null:
		lamps.layers = LAMP_RENDER_LAYER
	var collision := _load_scene("%s/%s/%s_collision.glb" % [ASSET_DIR, id, id])
	if collision != null:
		var body := collision.instantiate()
		body.name = "Collision"
		body.set_meta(&"floor", floor_of_room(id))
		add_child(body)
	_add_camera_walls()
	_add_ramps(room.get("ramps", []), floor_of_room(id))
	var look: Dictionary = data.get("look", {})
	for fire: Dictionary in room.get("fires", []):
		_add_fire(fire)
	_add_lights(room["lights"], look)
	_add_props(room.get("props", []))
	_add_daylight(room.get("windows", []))
	_add_dust(room)
	for exit: Dictionary in room["exits"]:
		_add_exit(exit)
	if with_environment and not look.is_empty():
		_add_environment(look)
	for mesh: Node in find_children("*", "MeshInstance3D", true, false):
		_glowing.append(mesh as MeshInstance3D)
	var shade := _linear(Color(String(_mood.get("shade", "#5a58a8"))))
	shade *= float(_mood.get("shade_level", 0.0))
	for mesh in _glowing:
		mesh.set_instance_shader_parameter(&"shade", shade)
	_aim_bounce(room)
	set_daylight(daylight_color, daylight)
	return true


## Tells the surfaces where the bounced light comes from (the two strongest lights and the middle
## of the windows): baked light has no direction, and without one their relief would not show.
func _aim_bounce(room: Dictionary) -> void:
	var lamps: Array = room["lights"].duplicate()
	lamps.sort_custom(
		func(a: Dictionary, b: Dictionary) -> bool: return float(a["energy"]) > float(b["energy"])
	)
	var keys: Dictionary[StringName, Vector4] = {}
	var names: Array[StringName] = [&"key_fire", &"key_lamp"]
	for i in mini(lamps.size(), names.size()):
		keys[names[i]] = _key(_vector(lamps[i]["pos"]))
	var middle := Vector3.ZERO
	var glass := 0.0
	for window: Dictionary in room.get("windows", []):
		var area := float(window["size"][0]) * float(window["size"][1])
		middle += _vector(window["pos"]) * area
		glass += area
	if glass > 0.0:
		keys[&"key_day"] = _key(middle / glass)
	for mesh in _glowing:
		for key: StringName in keys:
			mesh.set_instance_shader_parameter(key, keys[key])


func _key(spot: Vector3) -> Vector4:
	var at := to_global(spot) if is_inside_tree() else transform * spot
	return Vector4(at.x, at.y, at.z, 1.0)


## The walls and the ceiling as they are drawn, for the camera alone (see CameraWalls).
func _add_camera_walls() -> void:
	var walls := CameraWalls.new().body_of(
		_model,
		func(part: String) -> bool: return part.begins_with("Wall") or part.begins_with("Ceiling")
	)
	walls.transform = _model.transform
	add_child(walls)


## True for the exits to the street: &"outside", or &"outside_<name>" for a second street door.
static func is_way_out(to: StringName) -> bool:
	return String(to).begins_with(String(OUTSIDE))


## Cellars and workshops with a fire are paved; the other rooms have boards.
static func floor_of_room(id: StringName) -> String:
	for word: String in STONE_FLOORS:
		if String(id).contains(word):
			return "stone"
	return "wood"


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
	_hide_props_on_cut_walls(enabled)


## What sits on the sill or shelf of a removed wall goes away with it, or it would float in the air.
func _hide_props_on_cut_walls(enabled: bool) -> void:
	var props := get_node_or_null("Props")
	if props == null:
		return
	var half := _vector([_data["size"][0], 0.0, _data["size"][1]]) * 0.5
	var groups: Array = CUTAWAY[_data.get("cam", "front")]
	for body: Node3D in props.get_children():
		var front := groups.has("WallFront") and body.position.z > half.z - CUT_WALL_DEPTH
		var right := groups.has("WallRight") and body.position.x > half.x - CUT_WALL_DEPTH
		if body.position.y > 0.3 and (front or right):
			body.visible = not enabled


func _add_lights(lights: Array, look: Dictionary) -> void:
	for i in lights.size():
		var entry: Dictionary = lights[i]
		var own: Dictionary = (_mood.get("lights", {}) as Dictionary).get(str(i), {})
		var light := OmniLight3D.new()
		light.name = "Light%d" % i
		light.position = _vector(entry["pos"])
		light.light_color = Color(String(own.get("color", entry["color"])))
		light.light_energy = float(entry["energy"]) * float(look.get("light_gain", 1.0))
		light.light_energy *= float(own.get("energy", 1.0)) * float(_mood.get("fire", 1.0))
		light.omni_range = float(entry["range"]) * float(look.get("range_gain", 1.0))
		light.omni_range *= float(own.get("range", 1.0))
		light.omni_attenuation = 1.35
		light.light_specular = LAMP_SHINE
		light.shadow_enabled = i < shadow_lights
		light.shadow_blur = 1.8
		light.shadow_bias = 0.05
		light.shadow_normal_bias = 3.5
		light.light_cull_mask &= ~LAMP_RENDER_LAYER
		light.shadow_caster_mask &= ~LAMP_RENDER_LAYER
		light.set_meta(&"base_energy", light.light_energy)
		add_child(light)
		var hearth := _hearth_near(light.position)
		if hearth != null:
			light.set_meta(&"base_position", light.position)
			_hearth_lights[light] = hearth
		else:
			_candles.append(light)


## Colour and strength (1 = midday) of what comes in from the windows: call it as the hour changes,
## for example with the light of the sun and the horizon colour of the open world.
func set_daylight(color: Color, energy: float) -> void:
	daylight_color = color
	daylight = maxf(energy, 0.0)
	_lamp_level = lerpf(1.0, float(_mood.get("lamp_day", 1.0)), minf(daylight, 1.0))
	# The bounced light is baked for hearth and lanterns together: it goes down half as much.
	_fire_level = float(_mood.get("fire", 1.0)) * lerpf(1.0, _lamp_level, 0.5)
	var beam := float(_mood.get("beam", 1.0))
	var beam_color := color * Color(String(_mood.get("beam_color", "#ffffff")))
	var tint := _linear(color) * daylight * float(_mood.get("day", 1.0))
	for mesh: Node in find_children("*", "MeshInstance3D", true, false):
		(mesh as MeshInstance3D).set_instance_shader_parameter(&"day_tint", tint)
		(mesh as MeshInstance3D).set_instance_shader_parameter(&"fire_level", _fire_level)
	if _shafts != null:
		_shafts.visible = daylight > 0.05
		_shafts.set_instance_shader_parameter(
			&"day_tint", _linear(beam_color) * daylight * pow(beam, RIBBON_SHARE)
		)
	for light in _day_lights:
		light.light_color = beam_color
		light.light_energy = 5.0 * daylight * beam
		light.visible = daylight > 0.02
	for light in _candles:
		light.light_energy = float(light.get_meta(&"base_energy")) * _lamp_level
	if _environment != null:
		var fire := _vector(_data.get("bounce", [0.3, 0.25, 0.22])) * _fire_level
		var day := _vector(_data.get("bounce_day", [0.0, 0.0, 0.0])) * tint
		var sum := (fire + day) * BOUNCE_ENERGY
		_environment.ambient_light_color = Color(sum.x, sum.y, sum.z).linear_to_srgb()


## Unseen slopes over the stairs that the model has steeper than Wren walks: each one is
## [foot, top, width], the middle of its two ends.
func _add_ramps(ramps: Array, floor_kind: String) -> void:
	if ramps.is_empty():
		return
	var body := StaticBody3D.new()
	body.name = "Ramps"
	body.set_meta(&"floor", floor_kind)
	for ramp: Array in ramps:
		var foot := _vector(ramp[0])
		var top := _vector(ramp[1])
		var side := (top - foot).cross(Vector3.UP).normalized() * float(ramp[2]) * 0.5
		var points := PackedVector3Array()
		for corner: Vector3 in [foot - side, foot + side, top + side, top - side]:
			points.append(corner)
			points.append(corner + Vector3.DOWN * RAMP_THICKNESS)
		var shape := ConvexPolygonShape3D.new()
		shape.points = points
		var slab := CollisionShape3D.new()
		slab.shape = shape
		body.add_child(slab)
	add_child(body)


func _add_fire(entry: Dictionary) -> void:
	var fire := HearthFire.new()
	fire.name = "Hearth%d" % _hearths.size()
	fire.size = Vector2(float(entry["size"][0]) * 1.9, float(entry["size"][1]) * 1.15)
	fire.depth = fire.size.x * 0.35
	fire.noise_seed = _hearths.size() + 1
	fire.position = _vector(entry["pos"])
	add_child(fire)
	_hearths.append(fire)
	LandSpot.add_fire(self, fire.position, _hearths.size() - 1)


func _hearth_near(spot: Vector3) -> HearthFire:
	for hearth in _hearths:
		if hearth.position.distance_to(spot) < 1.6:
			return hearth
	return null


## Loose objects: one frozen body each under "Props", with prop_kind, action (take, move, examine)
## and, when it can be picked up, item_id as metadata. What happens to them is up to the game.
func _add_props(entries: Array) -> void:
	if entries.is_empty():
		return
	var kinds := load_data(PROPS_PATH)
	var root := Node3D.new()
	root.name = "Props"
	add_child(root)
	for i in entries.size():
		var entry: Dictionary = entries[i]
		var label := String(entry["name"])
		var scene := _load_scene("%s/props/%s.glb" % [ASSET_DIR, label])
		if scene == null or not kinds.has(label):
			push_warning("InteriorRoom: object '%s' not found" % label)
			continue
		var body := _make_prop(kinds[label], scene)
		body.name = "%s_%02d" % [label, i]
		var turn: Array = entry["quat"]
		body.transform = Transform3D(
			Basis(Quaternion(turn[0], turn[1], turn[2], turn[3]).normalized()),
			_vector(entry["pos"])
		)
		root.add_child(body)
		_light_prop(body, _vector(entry["fire"]), _vector(entry["day"]))


func _make_prop(kind: Dictionary, scene: PackedScene) -> RigidBody3D:
	var body := RigidBody3D.new()
	body.freeze = true
	body.collision_layer = PROP_LAYER | (WORLD_LAYER if kind["solid"] else 0)
	body.collision_mask = WORLD_LAYER | PROP_LAYER
	body.set_meta(&"prop_kind", StringName(String(kind["kind"])))
	body.set_meta(&"action", StringName(String(kind["action"])))
	if kind.has("item_id"):
		body.set_meta(&"item_id", StringName(String(kind["item_id"])))
		body.set_meta(&"amount", int(kind.get("amount", 1)))
	var model := scene.instantiate()
	dress(model)
	body.add_child(model)
	var size := _vector(kind["size"])
	var shape := CollisionShape3D.new()
	if kind["shape"] == "cylinder":
		var cylinder := CylinderShape3D.new()
		cylinder.height = size.y
		cylinder.radius = (size.x + size.z) * 0.25
		shape.shape = cylinder
	else:
		var box := BoxShape3D.new()
		box.size = size
		shape.shape = box
	shape.position = _vector(kind["center"])
	body.add_child(shape)
	return body


## Call it when an object has been put somewhere else: its shading follows the new place.
func refresh_prop(body: Node3D) -> void:
	var light := bounce_at(to_local(body.global_position) + Vector3.UP * 0.1)
	_light_prop(body, light[0], light[1])


## Bounced light at `spot` (room coordinates): [firelight, daylight], both linear. For moved
## objects and for characters.
func bounce_at(spot: Vector3) -> Array[Vector3]:
	var grid: Dictionary = _data.get("probes", {})
	if grid.is_empty():
		return [_vector(_data.get("bounce", [0.3, 0.25, 0.22])), Vector3.ZERO]
	var count := _vector(grid["count"])
	var place := (spot - _vector(grid["origin"])) / _vector(grid["step"])
	place = place.clamp(Vector3.ZERO, count - Vector3.ONE)
	var low := place.floor()
	var values: Array = grid["data"]
	var fire := Vector3.ZERO
	var day := Vector3.ZERO
	var total := 0.0
	for corner in 8:
		var cell := low + Vector3(corner & 1, (corner >> 1) & 1, (corner >> 2) & 1)
		cell = cell.min(count - Vector3.ONE)
		var near := Vector3.ONE - (cell - place).abs()
		var at := int((cell.y * count.z + cell.z) * count.x + cell.x) * 6
		var one := Vector3(values[at], values[at + 1], values[at + 2])
		var two := Vector3(values[at + 3], values[at + 4], values[at + 5])
		# Points inside furniture are black: they do not count.
		var weight := maxf(near.x * near.y * near.z, 0.001)
		if (one + two).length() < 0.004:
			weight *= 0.01
		fire += one * weight
		day += two * weight
		total += weight
	return [fire / total, day / total]


func _light_prop(body: Node3D, fire: Vector3, day: Vector3) -> void:
	for mesh: Node in body.find_children("*", "MeshInstance3D", true, false):
		var visual := mesh as MeshInstance3D
		visual.set_instance_shader_parameter(&"local_fire", Vector4(fire.x, fire.y, fire.z, 1.0))
		visual.set_instance_shader_parameter(&"local_day", Vector4(day.x, day.y, day.z, 1.0))


## A soft ribbon of light and a patch on the floor for every window.
func _add_daylight(windows: Array) -> void:
	if windows.is_empty():
		return
	var slope := float(_mood.get("slope", BEAM_SLOPE))
	var material := load(ASSET_DIR + "/interior_shaft.tres") as Material
	var cookie := load(ASSET_DIR + "/interior_window_cookie.png") as Texture2D
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for channel in 4:
		tool.set_custom_format(channel, SurfaceTool.CUSTOM_RGBA_FLOAT)
	for i in windows.size():
		var center := _vector(windows[i]["pos"])
		var inward := _vector(windows[i]["dir"])
		var size := Vector2(windows[i]["size"][0], windows[i]["size"][1])
		if Vector2(center.x, center.z).length() < 0.1 and center.y - size.y * 0.5 < LOWEST_SILL:
			continue
		# Hatches and skylights may be written with their outer side: light comes down all the same.
		inward.y = -absf(inward.y) if absf(inward.y) > 0.3 else inward.y
		var fall := (inward + Vector3.DOWN * slope).normalized()
		_add_shaft(tool, center, inward.normalized(), fall, size, i)
		var spot := SpotLight3D.new()
		spot.name = "Daylight%d" % i
		spot.light_projector = cookie
		spot.spot_range = 5.5
		spot.spot_angle = 27.0
		spot.spot_attenuation = 0.7
		spot.light_specular = 0.8
		add_child(spot)
		_day_lights.append(spot)
		var top := center + inward * 0.12
		spot.look_at_from_position(top, top + fall, _sideways(fall).cross(fall))
	var shafts := MeshInstance3D.new()
	shafts.name = "Shafts"
	shafts.mesh = tool.commit()
	shafts.material_override = material
	shafts.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shafts)
	_shafts = shafts


## Level direction across a beam; a beam that falls straight from a hatch has any.
func _sideways(fall: Vector3) -> Vector3:
	return Vector3.RIGHT if absf(fall.y) > 0.98 else fall.cross(Vector3.UP).normalized()


## The box of air lit by one window, from the pane to the floor: interior_shaft.gdshader measures
## how much of it the sight crosses. Every corner carries the axes of the beam and its size (m).
func _add_shaft(
	tool: SurfaceTool, top: Vector3, inward: Vector3, fall: Vector3, size: Vector2, seed: int
) -> void:
	var length := minf((top.y + size.y * 0.3) / maxf(0.1, -fall.y), SHAFT_LENGTH)
	var side := _sideways(fall)
	var over := side.cross(fall).normalized()
	# A tall pane looks lower to the light that comes down through it.
	var half := Vector2(size.x, size.y * maxf(0.35, Vector2(fall.x, fall.z).length())) * 0.5
	var way_in := Vector2(over.dot(inward), fall.dot(inward))
	var corners: Array[Vector3] = []
	for corner in 8:
		corners.append(
			Vector3(
				half.x * SHAFT_SPREAD * (1.0 if corner & 1 else -1.0),
				half.y * SHAFT_SPREAD * (1.0 if corner & 2 else -1.0),
				length if corner & 4 else 0.0
			)
		)
	for index: int in SHAFT_BOX:
		var at := corners[index]
		tool.set_uv(way_in)
		tool.set_custom(0, Color(at.x, at.y, at.z, fmod(seed * 0.37, 1.0)))
		tool.set_custom(1, Color(side.x, side.y, side.z, half.x))
		tool.set_custom(2, Color(over.x, over.y, over.z, half.y))
		tool.set_custom(3, Color(fall.x, fall.y, fall.z, length))
		tool.add_vertex(top + side * at.x + over * at.y + fall * at.z)


func _add_dust(room: Dictionary) -> void:
	if dust_motes <= 0:
		return
	var size := _vector(room.get("size", [4, 4, 3]))
	var motes := GPUParticles3D.new()
	motes.name = "Dust"
	motes.amount = dust_motes
	motes.lifetime = 14.0
	motes.preprocess = 14.0
	motes.position = Vector3(0.0, size.z * 0.42, 0.0)
	var volume := Vector3(size.x, size.z, size.y)
	motes.visibility_aabb = AABB(volume * -0.6, volume * 1.2)
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(size.x * 0.42, size.z * 0.34, size.y * 0.42)
	process.gravity = Vector3(0.0, -0.004, 0.0)
	process.initial_velocity_min = 0.01
	process.initial_velocity_max = 0.05
	process.spread = 180.0
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 0.12
	process.turbulence_noise_scale = 2.0
	process.scale_min = 0.5
	process.scale_max = 1.4
	motes.process_material = process
	var card := QuadMesh.new()
	card.size = Vector2(0.012, 0.012)
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	look.albedo_texture = _mote_texture()
	look.albedo_color = Color(1.0, 0.88, 0.68, 0.55)
	card.material = look
	motes.draw_pass_1 = card
	add_child(motes)


func _mote_texture() -> GradientTexture2D:
	var ramp := Gradient.new()
	ramp.set_color(0, Color.WHITE)
	ramp.set_color(1, Color(1, 1, 1, 0))
	var texture := GradientTexture2D.new()
	texture.gradient = ramp
	texture.width = 32
	texture.height = 32
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(0.95, 0.5)
	return texture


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
	# The room carries its own bounced light: this ambient only reaches characters and loose props
	# (set_daylight fills in the colour).
	env.ambient_light_energy = 1.0
	_environment = env
	# Same curve and white point as the open world (day_night_cycle.gd).
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.tonemap_exposure = float(look.get("exposure", 1.0)) * float(_mood.get("exposure", 1.0))
	env.ssao_enabled = true
	env.ssao_radius = 0.7
	env.ssao_intensity = 3.0
	env.ssao_light_affect = 0.45
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.05
	env.adjustment_saturation = 0.94
	if _mood.has("grade"):
		env.adjustment_color_correction = _table_of(_mood["grade"])
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_hdr_threshold = 1.0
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


## The colour table of a grade, kept for the next room that asks for the same one.
static func _table_of(spec: Dictionary) -> ImageTexture3D:
	var key := JSON.stringify(spec)
	if not _grades.has(key):
		var texture := ImageTexture3D.new()
		var slices := LandGrade.table_slices(LandGrade.graded_slices(spec), 1.0)
		var side := LandGrade.SIDE
		texture.create(Image.FORMAT_RGB8, side, side, side, false, slices)
		_grades[key] = texture
	return _grades[key]


func _linear(color: Color) -> Vector3:
	var linear := color.srgb_to_linear()
	return Vector3(linear.r, linear.g, linear.b)


func _load_scene(path: String) -> PackedScene:
	return load(path) as PackedScene if ResourceLoader.exists(path) else null


func _vector(value: Array) -> Vector3:
	return Vector3(float(value[0]), float(value[1]), float(value[2]))
