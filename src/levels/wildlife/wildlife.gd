## The small life of a land: birds that get up as Wren passes, hares and squirrels that bolt,
## hens around the houses, ducks, trout under the surface, frogs that leap from the bank,
## butterflies and dragonflies. Where each group lives is in `data_path`, how each kind looks
## and behaves in `data/wildlife_kinds.json`; heights and water are asked to the land, so the
## spots follow the ground when it changes. A group is built and moved only near Wren, as one
## MultiMesh: the beating of wings, tails and legs is in the shader.
## Add it as a child of a land scene.
class_name Wildlife
extends Node3D

## An animal took fright: the hook for its sound.
signal startled(kind: String, at: Vector3)

const KINDS_PATH := "res://src/levels/wildlife/data/wildlife_kinds.json"
const MODEL_DIR := "res://assets/art/3d/wildlife/"
const PAINT := preload("res://src/levels/wildlife/critter.gdshader")
const INK := preload("res://src/levels/wildlife/critter_ink.gdshader")
## A group wakes within its kind's reach plus its radius, and sleeps this much farther (m).
const HYSTERESIS := 8.0
## Groups farther than this (m) are moved every other frame.
const FINE_RANGE := 24.0
## The transform of an animal that is not to be seen.
const GONE := Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.ZERO)

@export_file("*.json") var data_path := ""

var groups: Array[Group] = []

var _kinds: Dictionary = {}
var _world: Node
var _clock: DayNightCycle
var _meshes: Dictionary = {}
var _frame := 0
var _time := 0.0


class Group:
	var kind: String
	var spec: Dictionary
	var centre: Vector2
	var radius: float
	var count: int
	var seed_value: int
	var built := false
	var awake := false
	var rest: MultiMeshInstance3D
	var fly: MultiMeshInstance3D
	var animals: Array[Animal] = []


class Animal:
	var home: Vector3
	var at: Vector3
	var goal: Vector3
	var velocity: Vector3
	var yaw := 0.0
	var size := 1.0
	var phase := 0.0
	var pace := 0.0
	var timer := 0.0
	var state := &"idle"


func _ready() -> void:
	_kinds = JSON.parse_string(FileAccess.get_file_as_string(KINDS_PATH))
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(data_path))
	for i in data["groups"].size():
		var entry: Dictionary = data["groups"][i]
		var group := Group.new()
		group.kind = entry["kind"]
		group.spec = _kinds[group.kind]
		group.centre = Vector2(entry["x"], entry["z"])
		group.radius = entry["r"]
		group.count = int(entry["count"])
		group.seed_value = hash("%s %d" % [group.kind, i])
		groups.append(group)
	_world = get_parent()
	var voices := WildlifeVoices.new()
	voices.name = "Voices"
	add_child(voices)
	voices.setup(self, _kinds)


func _process(delta: float) -> void:
	# Without Wren (captures and benches) the animals answer to the camera.
	var player := _world.get("player") as Node3D
	if player == null:
		player = get_viewport().get_camera_3d()
	if player == null or _world.get("terrain") == null:
		return
	if _clock == null:
		_clock = _world.get_node_or_null("DayNightCycle") as DayNightCycle
	_frame += 1
	_time += delta
	var wren := player.global_position
	var at := Vector2(wren.x, wren.z)
	var hour := _clock.time_of_day if _clock != null else 12.0
	var wet := _is_wet(hour)
	for i in groups.size():
		var group := groups[i]
		var distance := at.distance_to(group.centre) - group.radius
		var reach := float(group.spec["reach"]) + (HYSTERESIS if group.awake else 0.0)
		var awake := distance < reach and is_out(group.spec, hour, wet)
		if awake != group.awake:
			group.awake = awake
			if awake and not group.built:
				_build(group)
			_show(group, awake)
		if not group.awake:
			continue
		if distance > FINE_RANGE:
			if (_frame + i) % 2 == 0:
				_move(group, delta * 2.0, wren)
		else:
			_move(group, delta, wren)


## Whether a kind is about at this hour and in this weather.
static func is_out(spec: Dictionary, hour: float, wet: bool) -> bool:
	if wet and not bool(spec["in_rain"]):
		return false
	var hours: Array = spec["hours"]
	return hour >= float(hours[0]) and hour < float(hours[1])


func _is_wet(hour: float) -> bool:
	if _clock == null:
		return false
	var showers: Dictionary = _clock.get("_showers")
	if Showers.amount(_clock.day, hour, showers) > 0.3:
		return true
	var rain: Dictionary = _clock.get("_rain_presets")
	return float(rain.get(_world.get("current_preset"), 0.0)) > 0.3


func _show(group: Group, shown: bool) -> void:
	for node: MultiMeshInstance3D in [group.rest, group.fly]:
		if node != null:
			node.visible = shown


func _build(group: Group) -> void:
	group.built = true
	var rng := RandomNumberGenerator.new()
	rng.seed = group.seed_value
	var scales: Array = group.spec["scale"]
	for i in group.count:
		var spot: Variant = _find_spot(group, rng)
		if spot == null:
			continue
		var animal := Animal.new()
		animal.home = spot
		animal.at = spot
		animal.goal = spot
		animal.yaw = rng.randf() * TAU
		animal.size = rng.randf_range(float(scales[0]), float(scales[1]))
		animal.phase = rng.randf() * TAU
		animal.timer = rng.randf_range(0.2, 3.0)
		group.animals.append(animal)
	if group.animals.is_empty():
		return
	group.rest = _make_instances(group, String(group.spec["model"]), rng)
	if group.spec.has("fly_model"):
		group.fly = _make_instances(group, String(group.spec["fly_model"]), rng)


func _make_instances(
	group: Group, model: String, rng: RandomNumberGenerator
) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = _mesh(model)
	many.instance_count = group.animals.size()
	var tints: Array = group.spec["tints"]
	for i in many.instance_count:
		many.set_instance_color(i, Color(tints[rng.randi() % tints.size()]))
		many.set_instance_transform(i, GONE)
	var node := MultiMeshInstance3D.new()
	node.name = "%s_%s" % [group.kind, model]
	node.multimesh = many
	node.material_override = _material(group.spec)
	# Moved every drawn frame, not at the physics tick.
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The animals stray from their spots: the box covers the farthest a flight can take them.
	var middle := group.animals[0].home
	var half := Vector3.ONE * (group.radius + 40.0)
	node.custom_aabb = AABB(middle - half, half * 2.0)
	add_child(node)
	return node


func _mesh(model: String) -> Mesh:
	if not _meshes.has(model):
		var scene := (load(MODEL_DIR + model + ".glb") as PackedScene).instantiate()
		var found := scene.find_children("*", "MeshInstance3D", true, false)
		_meshes[model] = (found[0] as MeshInstance3D).mesh
		scene.free()
	return _meshes[model]


func _material(spec: Dictionary) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = PAINT
	var layers: Array[ShaderMaterial] = [paint]
	if float(spec["ink"]) > 0.0:
		var ink := ShaderMaterial.new()
		ink.shader = INK
		ink.set_shader_parameter("width", float(spec["ink"]))
		paint.next_pass = ink
		layers.append(ink)
	var values: Dictionary = spec["shader"]
	for key: String in values:
		for layer in layers:
			layer.set_shader_parameter(key, float(values[key]))
	return paint


# --- where things are --------------------------------------------------------


## Height of the water over a spot of the ground, NAN where it is dry: the lake of the land,
## or the shallow run of its river.
func water_at(x: float, z: float) -> float:
	var layout: StillmereLayout = _world.get("layout")
	var bed: float = _world.call("height_at", x, z)
	if layout.has_water():
		var level := layout.water_level()
		return level if level > bed else NAN
	if not layout.data.has("river"):
		return NAN
	var points: Array = layout.data["river"]["pts"]
	var at := Vector2(x, z)
	for i in points.size() - 1:
		var a := Vector2(points[i][0], points[i][1])
		var b := Vector2(points[i + 1][0], points[i + 1][1])
		var near := Geometry2D.get_closest_point_to_segment(at, a, b)
		if at.distance_to(near) < CedarDeepWorld.RIVER_WIDTH * 0.35:
			return bed + Brook.DEPTH
	return NAN


## A spot of the group's surface inside its circle, or null when the land has none there.
func _find_spot(group: Group, rng: RandomNumberGenerator) -> Variant:
	var surface := String(group.spec["surface"])
	var raised := float(group.spec.get("raised", 0.0))
	var low: Variant = null
	for attempt in 60:
		var around := Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * group.radius
		var x := group.centre.x + around.x
		var z := group.centre.y + around.y
		var ground: float = _world.call("height_at", x, z)
		if is_nan(ground):
			continue
		var water := water_at(x, z)
		match surface:
			"water":
				if not is_nan(water) and water - ground >= float(group.spec["min_depth"]):
					return Vector3(x, water, z)
			"shore":
				if is_nan(water) and _near_water(x, z, 1.6):
					return Vector3(x, ground, z)
			_:
				if not is_nan(water):
					continue
				var top := _top_at(x, z, ground, float(group.spec.get("climbs", 1.5)))
				# Roofs, rails and stumps first: on the ground the grass hides them.
				if top.y - ground >= raised:
					return top
				if low == null:
					low = top
	return low


func _near_water(x: float, z: float, reach: float) -> bool:
	for k in 8:
		var step := Vector2.from_angle(TAU * k / 8.0) * reach
		if not is_nan(water_at(x + step.x, z + step.y)):
			return true
	return false


## The first solid thing under `above` metres over the ground: a roof, a deck, a stump.
func _top_at(x: float, z: float, ground: float, above := 7.0) -> Vector3:
	var query := PhysicsRayQueryParameters3D.create(
		Vector3(x, ground + above, z), Vector3(x, ground - 0.5, z), StillmereWorld.LAYER_WORLD
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or (hit["normal"] as Vector3).y < 0.6:
		return Vector3(x, ground, z)
	return Vector3(x, maxf((hit["position"] as Vector3).y, ground), z)


# --- what they do -------------------------------------------------------------


func _move(group: Group, delta: float, wren: Vector3) -> void:
	if group.rest == null:
		return
	var behaviour := String(group.spec["behaviour"])
	for i in group.animals.size():
		var animal := group.animals[i]
		animal.timer -= delta
		match behaviour:
			"perch":
				_perch(group, animal, i, delta, wren)
			"ground", "float":
				_walk(group, animal, i, delta, wren, behaviour == "float")
			"swim":
				_swim(group, animal, i, delta, wren)
			"leap":
				_leap(group, animal, i, delta, wren)
			_:
				_fly_about(group, animal, i, delta, wren, behaviour == "dart")


static func _flat_distance(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _scare(group: Group, animal: Animal, wren: Vector3, state: StringName) -> void:
	var away := animal.at - wren
	away.y = 0.0
	if away.length_squared() < 0.01:
		away = Vector3.FORWARD
	animal.velocity = away.normalized().rotated(Vector3.UP, sin(animal.phase * 3.0) * 0.5)
	animal.state = state
	startled.emit(group.kind, animal.at)


## Turns smoothly to face a direction of travel (the models look toward -Z).
static func _face(animal: Animal, direction: Vector3, delta: float, rate := 9.0) -> void:
	if Vector2(direction.x, direction.z).length_squared() > 0.0001:
		animal.yaw = lerp_angle(animal.yaw, atan2(-direction.x, -direction.z), rate * delta)


static func _write(
	node: MultiMeshInstance3D,
	index: int,
	animal: Animal,
	drive: Color,
	pitch := 0.0,
	lift := 0.0,
	roll := 0.0
) -> void:
	var basis := Basis.from_euler(Vector3(pitch, animal.yaw, roll)).scaled(
		Vector3.ONE * animal.size
	)
	var at := animal.at + Vector3(0.0, lift, 0.0)
	node.multimesh.set_instance_transform(index, Transform3D(basis, at))
	node.multimesh.set_instance_custom_data(index, drive)


## Head down and up again, in bouts.
static func _peck(timer: float, phase: float) -> float:
	if fmod(phase + timer * 0.35, 2.0) > 1.1:
		return 0.0
	return maxf(0.0, sin(timer * 9.0 + phase)) * 0.9


func _perch(group: Group, animal: Animal, index: int, delta: float, wren: Vector3) -> void:
	var flee := float(group.spec["flee"])
	if animal.state == &"idle":
		if animal.at.distance_to(wren) < flee:
			_scare(group, animal, wren, &"rise")
			# Not all at once: the flock goes up in a ragged burst.
			animal.timer = fposmod(animal.phase, 1.0) * 0.35
			group.rest.multimesh.set_instance_transform(index, GONE)
			return
		if animal.timer <= 0.0:
			animal.timer = 0.8 + fposmod(animal.phase * 7.0 + animal.timer, 2.5)
			animal.yaw += sin(animal.phase + animal.at.x + _time * 60.0) * 1.4
		# A hop between one look and the next.
		var hop := sin(clampf(animal.timer / 0.22, 0.0, 1.0) * PI) * 0.05
		var drive := Color(0.0, animal.phase, 0.0, _peck(animal.timer, animal.phase))
		_write(group.rest, index, animal, drive, 0.0, hop)
	elif animal.state == &"rise":
		if animal.timer > 0.0:
			_write(group.rest, index, animal, Color(0.0, animal.phase, 0.0, 0.0))
			return
		group.rest.multimesh.set_instance_transform(index, GONE)
		animal.state = &"air"
		animal.timer = 4.5
		var speed := float(group.spec["speed"])
		animal.velocity = animal.velocity * speed * 0.6 + Vector3.UP * speed * 0.65
	elif animal.state == &"air":
		var heading := Vector3(animal.velocity.x, 0.0, animal.velocity.z).normalized()
		animal.velocity += heading.rotated(Vector3.UP, sin(animal.phase) * 1.2) * delta * 3.0
		animal.velocity.y = move_toward(animal.velocity.y, 0.6, delta * 1.6)
		animal.at += animal.velocity * delta
		_face(animal, animal.velocity, delta)
		# Bursts of wingbeats and short glides, rising and sinking with them.
		var cycle := fposmod(animal.timer * 2.2 + animal.phase, 1.6)
		var beat := 1.0 if cycle > 0.45 else 0.12
		var bob := sin(cycle * TAU / 1.6) * 0.08
		var pitch := atan2(
			animal.velocity.y, Vector2(animal.velocity.x, animal.velocity.z).length()
		)
		var shrink := clampf(animal.timer, 0.0, 1.0)
		var size := animal.size
		animal.size = size * shrink
		_write(group.fly, index, animal, Color(beat, animal.phase, 0.0, 0.0), pitch * 0.6, bob)
		animal.size = size
		if animal.timer <= 0.0:
			group.fly.multimesh.set_instance_transform(index, GONE)
			animal.state = &"away"
			animal.timer = float(group.spec["back_after"])
	elif animal.timer <= 0.0 and animal.home.distance_to(wren) > flee * 2.2:
		animal.at = animal.home
		animal.state = &"idle"


func _walk(
	group: Group, animal: Animal, index: int, delta: float, wren: Vector3, afloat: bool
) -> void:
	var flee := float(group.spec["flee"])
	var speed := float(group.spec["speed"])
	var stays := bool(group.spec.get("stays", false))
	if animal.state == &"away":
		group.rest.multimesh.set_instance_transform(index, GONE)
		if animal.timer <= 0.0 and animal.home.distance_to(wren) > flee * 2.2:
			animal.at = animal.home
			animal.pace = 0.0
			animal.state = &"idle"
		return
	if animal.state != &"flee" and _flat_distance(animal.at, wren) < flee:
		_scare(group, animal, wren, &"flee")
		animal.timer = 0.9 if stays else 2.6
	var head := 0.0
	var wanted := 0.0
	var heading := Vector3.ZERO
	if animal.state == &"flee":
		heading = animal.velocity
		wanted = speed
		if animal.timer <= 0.0:
			animal.state = &"idle" if stays else &"away"
			animal.timer = 1.0 if stays else float(group.spec["back_after"])
	elif animal.state == &"walk":
		var to := animal.goal - animal.at
		to.y = 0.0
		heading = to.normalized()
		wanted = speed * 0.3
		if to.length() < 0.15 or animal.timer <= 0.0:
			animal.state = &"idle"
			animal.timer = 1.0 + fposmod(animal.phase * 3.0 + _time, 3.0)
	else:
		head = _peck(animal.timer, animal.phase)
		if animal.timer <= 0.0:
			var turn := animal.phase * 5.0 + _time
			var reach := minf(group.radius * 0.4, 2.5)
			animal.goal = animal.home + Vector3(cos(turn), 0.0, sin(turn)) * reach
			animal.state = &"walk"
			animal.timer = 4.0
	# Nothing starts or stops at once: it springs off and slows into its rest.
	animal.pace = move_toward(
		animal.pace, wanted, speed * delta * (4.0 if wanted > animal.pace else 2.5)
	)
	if wanted == 0.0 and animal.pace > 0.0:
		heading = Vector3(-sin(animal.yaw), 0.0, -cos(animal.yaw))
	var step := heading * animal.pace * delta
	var moving := clampf(animal.pace / (speed * 0.7), 0.0, 1.0)
	if step != Vector3.ZERO:
		_face(animal, step, delta)
		var to := animal.at + step
		var water := water_at(to.x, to.z)
		# Hens keep dry and ducks keep afloat: at the edge they turn aside.
		if is_nan(water) == afloat or (stays and _flat_distance(to, animal.home) > group.radius):
			animal.velocity = animal.velocity.rotated(Vector3.UP, 2.2)
			animal.goal = animal.home
		else:
			var y := water
			if not afloat:
				# Decks, porches and steps stay under their feet.
				var ground: float = _world.call("height_at", to.x, to.z)
				y = _top_at(to.x, to.z, maxf(ground, animal.at.y - 0.4), 1.2).y
			animal.at = Vector3(to.x, y, to.z)
	var lift := 0.0
	var pitch := 0.0
	var height := float(group.spec.get("hop", 0.0))
	if height > 0.0 and moving > 0.0:
		var bound := fposmod(_time * speed * 0.55 + animal.phase, 1.0)
		lift = sin(bound * PI) * height * moving
		pitch = cos(bound * PI) * 0.32 * moving
	if afloat:
		lift = sin(_time * 2.1 + animal.phase) * 0.012
	var size := animal.size
	if animal.state == &"flee" and not stays:
		animal.size = size * clampf(animal.timer / 0.35, 0.0, 1.0)
	_write(group.rest, index, animal, Color(0.0, animal.phase, moving, head), pitch, lift)
	animal.size = size


func _swim(group: Group, animal: Animal, index: int, delta: float, wren: Vector3) -> void:
	if animal.state != &"flee" and _flat_distance(animal.at, wren) < float(group.spec["flee"]):
		_scare(group, animal, wren, &"flee")
		animal.timer = 1.1
	var speed := float(group.spec["speed"])
	var urge := 0.25
	var heading := Vector3(-sin(animal.yaw), 0.0, -cos(animal.yaw))
	if animal.state == &"flee":
		heading = animal.velocity
		urge = 1.0
		speed *= 1.0 + 4.0 * clampf(animal.timer, 0.0, 1.0)
		if animal.timer <= 0.0:
			animal.state = &"idle"
	else:
		# A lazy wander that bends back toward home.
		heading = heading.rotated(Vector3.UP, sin(_time * 0.66 + animal.phase) * delta)
		var back := animal.home - animal.at
		if Vector2(back.x, back.z).length() > 2.5:
			heading = heading.slerp(back.normalized(), delta * 1.2).normalized()
	var to := animal.at + heading * speed * delta
	var water := water_at(to.x, to.z)
	var bed: float = _world.call("height_at", to.x, to.z)
	if is_nan(water) or water - bed < float(group.spec["min_depth"]) * 0.7:
		animal.velocity = animal.velocity.rotated(Vector3.UP, 2.4)
		animal.yaw += 3.0 * delta
	else:
		var depth := minf(float(group.spec["depth"]), (water - bed) * 0.6)
		animal.at = Vector3(to.x, water - depth, to.z)
		_face(animal, heading, delta, 5.0)
	_write(group.rest, index, animal, Color(0.0, animal.phase, urge, 0.0))


func _leap(group: Group, animal: Animal, index: int, _delta: float, wren: Vector3) -> void:
	var flee := float(group.spec["flee"])
	if animal.state == &"idle":
		if _flat_distance(animal.at, wren) < flee:
			_scare(group, animal, wren, &"leap")
			animal.goal = _water_near(animal.at, animal.velocity)
			animal.timer = 0.55
			_face(animal, animal.goal - animal.at, 1.0, 1.0)
		# The throat beats while it sits.
		var throat := maxf(0.0, sin(_time * 7.0 + animal.phase))
		_write(group.rest, index, animal, Color(0.0, animal.phase, 0.0, -throat))
	elif animal.state == &"leap":
		var done := 1.0 - clampf(animal.timer / 0.55, 0.0, 1.0)
		var from := animal.home
		animal.at = from.lerp(animal.goal, done)
		var pitch := lerpf(0.6, -0.7, done)
		var lift := sin(done * PI) * 0.45
		_write(group.rest, index, animal, Color(0.0, animal.phase, 1.0, 0.0), pitch, lift)
		if animal.timer <= 0.0:
			animal.state = &"away"
			animal.timer = float(group.spec["back_after"])
			group.rest.multimesh.set_instance_transform(index, GONE)
			startled.emit("splash", animal.goal)
	elif animal.timer <= 0.0 and animal.home.distance_to(wren) > flee * 2.0:
		animal.at = animal.home
		animal.state = &"idle"


func _water_near(from: Vector3, away: Vector3) -> Vector3:
	for turn: float in [0.0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4, PI]:
		for reach: float in [0.8, 1.5]:
			var to := from + away.rotated(Vector3.UP, turn) * reach
			var water := water_at(to.x, to.z)
			if not is_nan(water):
				return Vector3(to.x, water - 0.04, to.z)
	return from + away


func _fly_about(
	group: Group, animal: Animal, index: int, delta: float, wren: Vector3, darting: bool
) -> void:
	var near := animal.at.distance_to(wren + Vector3.UP * 0.6) < float(group.spec["flee"])
	var speed := float(group.spec["speed"])
	var time := _time
	if near and animal.state != &"flee":
		_scare(group, animal, wren, &"flee")
		animal.goal = animal.at + animal.velocity * 3.0 + Vector3.UP * 0.8
		animal.timer = 1.2
	elif animal.timer <= 0.0:
		animal.state = &"idle"
		var turn := animal.phase * 7.0 + time * 1.7
		var reach := 1.0 + fposmod(animal.phase * 3.0 + time, 2.0)
		# Over the tall grass, or they are never seen.
		var height := 0.9 + fposmod(animal.phase + time * 0.6, 0.8)
		animal.goal = animal.home + Vector3(cos(turn) * reach, height, sin(turn) * reach)
		# A dragonfly hangs still and darts; a butterfly never stops.
		animal.timer = 0.7 + fposmod(animal.phase * 5.0 + time, 1.8)
	var to := animal.goal - animal.at
	var pace := speed * (2.0 if animal.state == &"flee" else 1.0)
	var wanted := to.normalized() * pace * clampf(to.length() * (3.0 if darting else 1.0), 0.0, 1.0)
	animal.velocity = animal.velocity.lerp(wanted, clampf((10.0 if darting else 2.5) * delta, 0, 1))
	animal.at += animal.velocity * delta
	_face(animal, animal.velocity, delta, 8.0 if darting else 4.0)
	var lift := sin(time * 3.0 + animal.phase) * 0.015
	var roll := 0.0
	if not darting:
		lift = sin(time * 9.0 + animal.phase) * 0.07
		roll = sin(time * 4.3 + animal.phase) * 0.3
	_write(group.rest, index, animal, Color(1.0, animal.phase, 0.0, 0.0), 0.0, lift, roll)
