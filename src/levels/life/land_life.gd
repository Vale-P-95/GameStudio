## The life of the air of a land: birds that circle over a place, what drifts on the wind around
## the camera (pollen, seeds, frost, soot) and the swarms over hives and water. Everything moves
## in the shaders with the shared wind: here the hour, the rain and the wind are passed on, once a
## frame, and nothing is made or freed while playing. Data and reasons: `data/<land>_life.json`,
## format in README.md. Add it as a child of a land scene, next to WindField.
class_name LandLife
extends Node3D

const FLOCK := preload("res://src/levels/life/sky_flock.gdshader")
const MOTE := preload("res://src/levels/life/air_mote.gdshader")
const SHAPES: Array[String] = ["grain", "seed", "flake", "insect"]
## Length of the shader clock (project setting rendering/limits/time/time_rollover_secs).
const HOUR := 3600.0
## Seconds a flock takes to climb away or come back, and motes to thin out.
const FLOCK_LEAVES := 45.0
const MOTES_FADE := 12.0
## Hours over which something comes and goes at the ends of its day.
const EDGE := 0.5

@export_file("*.json") var data_path := ""


## One thing in the air, with the hours it keeps.
class Item:
	var node: MultiMeshInstance3D
	var material: ShaderMaterial
	var hours: Array
	var in_rain: bool
	var fade: float
	var key: StringName
	var shown := -1.0
	## Metres a second on a breeze, and the fall (motes only).
	var carry := 0.0
	var fall := 0.0
	var box := Vector3.ZERO
	var carried := Vector3.ZERO


var items: Array[Item] = []

var _world: Node
var _wind: WindField
var _clock: DayNightCycle
var _placed := false


func _ready() -> void:
	_world = get_parent()
	_wind = _world.get_node_or_null("WindField") as WindField
	_clock = _world.get_node_or_null("DayNightCycle") as DayNightCycle


func _process(delta: float) -> void:
	if not _placed:
		if _world.get("terrain") == null:
			return
		_placed = true
		_build(JSON.parse_string(FileAccess.get_file_as_string(data_path)))
	var hour := _clock.time_of_day if _clock != null else 12.0
	var wet := _wind != null and _wind.storm > 0.3
	var outside := _is_outside()
	for item in items:
		var wanted := out_at(item.hours, hour) * (0.0 if wet and not item.in_rain else 1.0)
		var was := item.shown
		item.shown = wanted if was < 0.0 else move_toward(was, wanted, delta / item.fade)
		if item.shown != was:
			item.material.set_shader_parameter(item.key, item.shown)
		item.node.visible = outside and item.shown > 0.0
		if item.box != Vector3.ZERO and _wind != null:
			_carry(item, delta)


## Share of a thing that is out at an hour; `hours` may run past midnight, as [20, 4].
static func out_at(hours: Array, hour: float) -> float:
	var from := float(hours[0])
	var to := float(hours[1])
	if to - from >= 24.0:
		return 1.0
	var length := fposmod(to - from, 24.0)
	var since := fposmod(hour - from, 24.0)
	if since > length:
		return 0.0
	return clampf(minf(since, length - since) / EDGE, 0.0, 1.0)


## The motes ride the wind at the strength it has now. The way is added up here: a shader that
## multiplied the clock by a changing strength would jump.
func _carry(item: Item, delta: float) -> void:
	var blow := _wind.direction()
	var force := WindField.strength_at(
		_wind.time(), _wind.strength, _wind.breathing, _wind.breathing_period
	)
	item.carried += Vector3(blow.x * force, 0.0, blow.y * force) * item.carry * delta
	item.carried.y -= item.fall * delta
	item.carried = item.carried.posmodv(item.box)
	item.material.set_shader_parameter(&"carried", item.carried)


func _is_outside() -> bool:
	var visits := _world.get("visits") as InteriorVisits
	return visits == null or visits.current_room == InteriorRoom.OUTSIDE


func _build(data: Dictionary) -> void:
	for spec: Dictionary in data.get("flocks", []):
		_add(make_flock(spec), spec, &"out_now", FLOCK_LEAVES)
	for spec: Dictionary in data.get("swarms", []):
		_add(make_motes(spec), spec, &"shown", MOTES_FADE)
	for spec: Dictionary in data.get("motes", []):
		var item := _add(make_motes(spec), spec, &"shown", MOTES_FADE)
		item.carry = float(spec.get("carry", 0.5))
		item.fall = float(spec.get("fall", 0.0))
		item.box = _vector(spec["box"])
	_add_sounds(data)


## Cloths, signs, chimes, hives, birds, the crack of the ice and the sounds of nature too.
func _add_sounds(data: Dictionary) -> void:
	var sounds := AirSounds.new()
	var layout := _world.get("layout") as StillmereLayout
	var specs: Array = data.get("sounds", [])
	if layout != null:
		var height_at := Callable(_world, "height_at")
		sounds.add_pieces(layout.data.get("objects", []), height_at)
		var lines: Dictionary = layout.data.get("lines", {})
		for crack: Array in lines.get("crevasse", []):
			sounds.add_crack(crack, height_at)
		sounds.add_nature(specs, layout.data.get("objects", []), lines, height_at)
	# Stillmere keeps its pieces in a file of their own.
	var levels: Variant = _world.get("levels_path")
	if levels is String and FileAccess.file_exists(levels):
		var pieces: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(levels))
		sounds.add_pieces(pieces.get("pieces", []), Callable(_world, "height_at"))
		sounds.add_nature(specs, pieces.get("pieces", []), {}, Callable(_world, "height_at"))
	var flocks: Array = data.get("flocks", [])
	for i in flocks.size():
		var flock := items[i]
		sounds.add_flock(
			flocks[i]["model"], flock.node.position, func() -> float: return flock.shown
		)
	var first := flocks.size()
	var swarms: Array = data.get("swarms", [])
	for i in swarms.size():
		if AirSounds.HUMMING in String(swarms[i].get("name", "")):
			var item := items[first + i]
			sounds.add_hive(item.node.position, func() -> float: return item.shown)
	add_child(sounds)


func _add(node: MultiMeshInstance3D, spec: Dictionary, key: StringName, fade: float) -> Item:
	var item := Item.new()
	item.node = node
	item.material = node.material_override as ShaderMaterial
	item.hours = spec.get("hours", [0, 24])
	item.in_rain = bool(spec.get("in_rain", false))
	item.key = key
	item.fade = fade
	items.append(item)
	if spec.has("at"):
		var at: Array = spec["at"]
		var ground: float = _world.call("height_at", float(at[0]), float(at[1]))
		var above := float(spec.get("above", 1.0))
		# Over a hole of the ground the height is unknown: the thing keeps to its own number.
		node.position = Vector3(
			float(at[0]), (0.0 if is_nan(ground) else ground) + above, float(at[1])
		)
	add_child(node)
	return item


## A flock that circles over a point of the land.
static func make_flock(spec: Dictionary) -> MultiMeshInstance3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(spec.get("why", spec["model"]))
	var scene := (
		(load(Wildlife.MODEL_DIR + String(spec["model"]) + ".glb") as PackedScene).instantiate()
	)
	var bird := (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	scene.free()
	var many := _instances(bird, int(spec["count"]))
	var sizes: Array = spec.get("scale", [0.9, 1.1])
	var tints: Array = spec.get("tints", ["#ffffff"])
	for i in many.instance_count:
		var grown := Vector3.ONE * rng.randf_range(float(sizes[0]), float(sizes[1]))
		many.set_instance_transform(i, Transform3D(Basis.from_scale(grown), Vector3.ZERO))
		many.set_instance_color(i, Color(tints[rng.randi() % tints.size()]))
		# Even steps with a little chance: they never bunch up on one side by accident.
		var share := (float(i) + rng.randf() * 0.7) / many.instance_count
		many.set_instance_custom_data(i, Color(share, rng.randf(), rng.randf(), rng.randf()))
	var ring: Array = spec["ring"]
	var stray: Array = spec.get("stray", [8, 4])
	var paint := ShaderMaterial.new()
	paint.shader = FLOCK
	paint.set_shader_parameter(
		"ring", Vector3(float(ring[0]), float(ring[1]), deg_to_rad(float(spec.get("heading", 0.0))))
	)
	paint.set_shader_parameter("laps", laps_for(float(spec["lap_seconds"])))
	paint.set_shader_parameter("stray", Vector2(float(stray[0]), float(stray[1])))
	paint.set_shader_parameter("spread", float(spec.get("spread", 1.0)))
	paint.set_shader_parameter("beating", float(spec.get("beating", 0.35)))
	var wings: Dictionary = spec.get("shader", {})
	for key: String in wings:
		paint.set_shader_parameter(key, float(wings[key]))
	var node := _node("Flock_%s" % spec["model"], many, paint)
	var wide := maxf(float(ring[0]), float(ring[1])) + float(stray[0]) * 2.0 + 3.0
	node.custom_aabb = AABB(
		Vector3(-wide, -float(stray[1]) * 2.0, -wide),
		Vector3(wide * 2.0, float(stray[1]) * 4.0 + 45.0, wide * 2.0)
	)
	return node


## Whole laps of a ring in the hour of the shader clock, so that its restart does not show.
static func laps_for(seconds: float) -> float:
	return maxf(1.0, roundf(HOUR / seconds))


## Motes around the camera, or a swarm at a place when `swarm` is given.
static func make_motes(spec: Dictionary) -> MultiMeshInstance3D:
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	var many := _instances(card, int(spec["count"]))
	var paint := ShaderMaterial.new()
	paint.shader = MOTE
	var colors: Array = spec["colors"]
	paint.set_shader_parameter("color_a", Color(colors[0]))
	paint.set_shader_parameter("color_b", Color(colors[colors.size() - 1]))
	var sizes: Array = spec["size"]
	paint.set_shader_parameter("size", Vector2(float(sizes[0]), float(sizes[1])))
	paint.set_shader_parameter("shape", SHAPES.find(String(spec.get("shape", "grain"))))
	for key: String in ["strength", "through", "wander", "shine"]:
		if spec.has(key):
			paint.set_shader_parameter(key, float(spec[key]))
	var node := _node("Motes_%s" % spec.get("name", "air"), many, paint)
	if spec.has("swarm"):
		var swarm: Array = spec["swarm"]
		var reach := float(spec.get("reach", 30.0))
		paint.set_shader_parameter("swarm", Vector2(float(swarm[0]), float(swarm[1])))
		paint.set_shader_parameter("swarm_reach", reach)
		var half := Vector3(float(swarm[0]), float(swarm[1]), float(swarm[0])) * 1.5
		node.custom_aabb = AABB(-half, half * 2.0)
		node.visibility_range_end = reach + half.x
	else:
		paint.set_shader_parameter("box", _vector(spec["box"]))
		# The cards follow the camera in the shader: they are always in view.
		node.custom_aabb = AABB(Vector3.ONE * -8000.0, Vector3.ONE * 16000.0)
	return node


static func _instances(mesh: Mesh, count: int) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = count
	for i in count:
		many.set_instance_transform(i, Transform3D.IDENTITY)
	return many


static func _node(title: String, many: MultiMesh, paint: ShaderMaterial) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	node.name = title
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return node


static func _vector(numbers: Array) -> Vector3:
	return Vector3(float(numbers[0]), float(numbers[1]), float(numbers[2]))
