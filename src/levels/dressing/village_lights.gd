## Open fires, warm lamps, chimney smoke and puddles of the villages, from the lists of a layout
## file: `fires` [x, z, height, scale], `lamps` [x, z, height, colour, energy, range, fade?],
## `smokes` [x, z, height, scale] and `puddles` [x, z, length, width, yaw].
## `lamp_fade` (m), when given, is the distance where the lamps start to fade.
## The lamps follow the clock of the land: low by day, full from dusk to dawn. All of them waver;
## those that hang in a lantern of the `objects` list also show their flame (LampGlow).
class_name VillageLights
extends Node3D

## Flame, embers, smoke and light of a fire.
const VFX_FIRE := "res://src/vfx/fire.tscn"
const PUDDLE_SHADER := "res://assets/art/shaders/puddle.gdshader"
## Distance where the lamps start to fade (m): far away the lit windows are enough.
const LAMP_FADE := 55.0
## Share of the energy that a lamp keeps under a high sun, and seconds between two updates.
const DAY_SHARE := 0.45
const UPDATE_EVERY := 0.2
## A puddle lies this much above the ground (m).
const PUDDLE_LIFT := 0.03
## A lamp this close to a lantern on the ground plane (m) burns inside it.
const IN_LANTERN := 0.5
## One lantern in this many draws moths.
const MOTHS_EVERY := 3

var _fade := LAMP_FADE
var _lamps: Array[OmniLight3D] = []
var _energies: Array[float] = []
var _clock: DayNightCycle
var _wait := 0.0
var _glow: LampGlow
var _time := 0.0
var _share := 1.0
var _night := 1.0
## Where they are going: a story moment that moves the clock lights the lamps little by little.
var _share_aim := 1.0
var _night_aim := 1.0
var _followed := false


## Adds everything the lists of `data` ask for to `host`. `height_at` is a
## Callable(x, z) -> float. Returns the node that holds it.
static func build(host: Node3D, data: Dictionary, height_at: Callable) -> VillageLights:
	var lights := VillageLights.new()
	lights.name = "VillageLights"
	var burning := KitFires.burning(host)
	for spec: Array in data.get("fires", []):
		# A piece that burns by itself only wants the sound.
		if KitFires.at(burning, _spot(spec, height_at)) != null:
			LandSpot.add_fire(lights, _spot(spec, height_at), 0)
			continue
		var fire := (load(VFX_FIRE) as PackedScene).instantiate() as Node3D
		fire.position = _spot(spec, height_at)
		fire.scale = Vector3.ONE * float(spec[3])
		lights.add_child(fire)
		LandSpot.add_fire(lights, fire.position, 0)
	for spec: Array in data.get("smokes", []):
		var smoke := ChimneySmoke.new()
		smoke.position = _spot(spec, height_at)
		smoke.size = float(spec[3])
		lights.add_child(smoke)
	lights._fade = float(data.get("lamp_fade", LAMP_FADE))
	for spec: Array in data.get("lamps", []):
		var hearth := KitFires.at(burning, _spot(spec, height_at))
		if hearth != null and hearth.with_light:
			hearth.shine(Color(String(spec[3])), float(spec[4]), float(spec[5]))
			continue
		lights._add_lamp(spec, height_at)
	lights._add_glow(data, height_at)
	lights._add_puddles(data.get("puddles", []), height_at)
	host.add_child(lights)
	return lights


## Share of its full energy that a lamp gives at an hour of the day; `day` is what it keeps at noon.
static func lamp_share(hour: float, day := DAY_SHARE) -> float:
	return lerpf(1.0, day, DayNightCycle.shaft_strength(hour))


func _process(delta: float) -> void:
	_time += delta
	_wait -= delta
	if _wait <= 0.0:
		_wait = UPDATE_EVERY
		_follow_clock()
	_share = move_toward(_share, _share_aim, delta / LightFade.SECONDS)
	_night = move_toward(_night, _night_aim, delta / LightFade.SECONDS)
	for i in _lamps.size():
		_lamps[i].light_energy = _energies[i] * _share * LampGlow.flicker(_time, i)
	if _glow != null:
		_glow.tick(_time, _night)


## Day and night share of the lamps; without a clock they stay full.
func _follow_clock() -> void:
	if _clock == null:
		_clock = _find_clock()
		if _clock == null:
			return
	_share_aim = lamp_share(_clock.time_of_day, _clock.lamp_day)
	_night_aim = DayNightCycle.night_amount(_clock.time_of_day)
	if not _followed:
		_followed = true
		_share = _share_aim
		_night = _night_aim


## The clock is a child of the land that holds this node.
func _find_clock() -> DayNightCycle:
	var land := get_parent()
	while land != null:
		for child in land.get_children():
			if child is DayNightCycle:
				return child
		land = land.get_parent()
	return null


func _add_lamp(spec: Array, height_at: Callable) -> void:
	var light := OmniLight3D.new()
	light.position = _spot(spec, height_at)
	light.light_color = Color(String(spec[3]))
	light.light_energy = float(spec[4])
	light.omni_range = float(spec[5])
	light.distance_fade_enabled = true
	# A seventh value ends an accent lamp sooner than the others.
	var fade := float(spec[6]) if spec.size() > 6 else _fade
	light.distance_fade_begin = fade
	light.distance_fade_length = fade * 0.4
	add_child(light)
	_lamps.append(light)
	_energies.append(light.light_energy)


## Fills the glass of every lantern that one of the lamps of `data` lights.
func _add_glow(data: Dictionary, height_at: Callable) -> void:
	var posts: Array = data.get("objects", []).filter(
		func(item: Dictionary) -> bool: return LampGlow.GLASS.has(item.get("k", ""))
	)
	var shown: Array[Dictionary] = []
	var specs: Array = data.get("lamps", [])
	for i in specs.size():
		var spot := Vector2(float(specs[i][0]), float(specs[i][1]))
		for post: Dictionary in posts:
			var x := float(post["x"])
			var z := float(post["z"])
			if spot.distance_to(Vector2(x, z)) > IN_LANTERN:
				continue
			var glass: Dictionary = LampGlow.GLASS[post["k"]]
			# The foot of the lantern, placed as ObjectPlacer places it.
			var foot := float(post["y"]) if post.has("y") else float(height_at.call(x, z))
			var yaw := float(post.get("yaw", 0.0))
			var at := Vector3(x, foot, z) + LampGlow.glass_offset(post["k"], yaw)
			var colour := Color(String(specs[i][3]))
			var moths := shown.size() % MOTHS_EVERY == 0
			shown.append(LampGlow.lamp(at, colour, glass["half"], i, true, moths))
			break
	if shown.is_empty():
		return
	_glow = LampGlow.create(shown)
	add_child(_glow)


func _add_puddles(specs: Array, height_at: Callable) -> void:
	if specs.is_empty():
		return
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE
	var water := ShaderMaterial.new()
	water.shader = load(PUDDLE_SHADER)
	water.set_shader_parameter("edge_noise", ChimneySmoke.FLOW_NOISE)
	plane.material = water
	var pools := MultiMesh.new()
	pools.transform_format = MultiMesh.TRANSFORM_3D
	pools.mesh = plane
	pools.instance_count = specs.size()
	for i in specs.size():
		pools.set_instance_transform(i, puddle_spot(specs[i], height_at))
	var node := MultiMeshInstance3D.new()
	node.name = "Puddles"
	node.multimesh = pools
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## Place and size of the puddle described by [x, z, length, width, yaw].
static func puddle_spot(spec: Array, height_at: Callable) -> Transform3D:
	var x := float(spec[0])
	var z := float(spec[1])
	var size := Vector3(float(spec[2]), 1.0, float(spec[3]))
	var turn := Basis(Vector3.UP, deg_to_rad(float(spec[4]))) * Basis.from_scale(size)
	return Transform3D(turn, Vector3(x, float(height_at.call(x, z)) + PUDDLE_LIFT, z))


static func _spot(spec: Array, height_at: Callable) -> Vector3:
	var x := float(spec[0])
	var z := float(spec[1])
	return Vector3(x, float(height_at.call(x, z)) + float(spec[2]), z)
