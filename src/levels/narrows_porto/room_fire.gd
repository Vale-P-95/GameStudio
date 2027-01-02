## The fire of a room: flames that climb from the logs, embers that breathe in their cracks, sparks
## when a log gives way and smoke drawn up the hood. One value, `level`, moves them all together
## with the light on the walls, or the fire would look pasted on.
class_name RoomFire
extends Node3D

const FLAME := preload("res://src/levels/narrows_porto/room_flame.gdshader")
const EMBERS := preload("res://src/levels/narrows_porto/room_embers.gdshader")
const SPARK := preload("res://assets/art/shaders/vfx_spark.gdshader")
## Flames breathe at 1.5 over the square root of their width in metres, in turns a second (Cetegen
## and Ahmed, 1993): a faster fire looks like a fault, a slower one like oil.
const BREATH := 1.5
## The bounced light was worked out for a point as bright as this one is two metres away.
const GLOW := 1.57
## How bright the flame is on the picture, whatever the eye does (`eye`): seen by an eye open on a
## dark room it would burn to white.
const FLAME_SEEN := 2.9
## From the first distance (m) to the second the sway of the shadows dies away: further off nobody
## sees it, and a light that stands still keeps the shadow it has already drawn.
const SWAY_SEEN := Vector2(10.0, 15.0)
## From here (m), and over FADE_LENGTH more, the light on who stands by it goes out: the glow on the
## walls stays, and its place in the shadow map is free for the lamps near the eye.
const LAMP_FADE := 30.0
const FADE_LENGTH := 8.0

## Width, height and depth of the flames (m).
@export var size := Vector3(0.46, 0.50, 0.34)
## Colour and strength of the light at one metre.
@export var light_color := Color(1.0, 0.64, 0.33)
@export var light_energy := 1.4
## A flame is wide, not a point: close by it fades more slowly than the square of the distance.
@export var light_fades := 1.35
@export var light_range := 7.0
@export var noise_seed := 3
## Whether the room around it throws shadows: a fire in the open air has no room.
@export var casts_shadows := true
## The render layers that stop its light: a house that is not a LitRoom adds its own.
@export_flags_3d_render var stopped_by := LitRoom.SHAPE_LAYER | LitRoom.GUEST_LAYER
## Whether two pictures are enough for its shadows, instead of six. Not in a large room: far from
## the hearth their points are so wide that they draw stripes on the walls.
@export var short_shadows := true
## Height of the bright heart over the bed (m).
@export var heart_height := 0.27

## Strength of the fire right now, around 1.0.
var level := 1.0
## How far the eye is open (LitRoom).
var eye := 1.35
## Share of its light that is seen on the room: by day the eye closes and a fire lights little more
## than its own hearth (LitRoom).
var share := 1.0
## How much its heart moves: at 0 the shadows stand still, and are drawn again only for who moves.
var sway := 1.0

var _time := 0.0
var _light: OmniLight3D
var _flame: ShaderMaterial
var _embers: ShaderMaterial
var _sparks: GPUParticles3D


func _ready() -> void:
	var noise := _noise()
	_flame = ShaderMaterial.new()
	_flame.shader = FLAME
	_flame.set_shader_parameter(&"noise", noise)
	_flame.set_shader_parameter(&"extent", size)
	var box := BoxMesh.new()
	box.size = Vector3(size.x * 1.5, size.y * 1.5, size.z * 1.5)
	box.material = _flame
	var flames := MeshInstance3D.new()
	flames.name = "Flames"
	flames.mesh = box
	flames.position.y = box.size.y * 0.5
	flames.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flames)
	_embers = ShaderMaterial.new()
	_embers.shader = EMBERS
	_embers.set_shader_parameter(&"noise", noise)
	var bed := PlaneMesh.new()
	bed.size = Vector2(size.x * 1.35, size.z * 1.5)
	bed.subdivide_width = 40
	bed.subdivide_depth = 34
	bed.material = _embers
	var coals := MeshInstance3D.new()
	coals.name = "Embers"
	coals.mesh = bed
	coals.position.y = 0.012
	coals.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(coals)
	_light = OmniLight3D.new()
	_light.light_color = light_color
	_light.omni_range = light_range
	_light.omni_attenuation = light_fades
	_light.light_size = 0.07
	_light.shadow_enabled = casts_shadows
	# Its walls stop it: of the harbour outside, drawn again at every flicker, nothing would be seen.
	_light.shadow_caster_mask = stopped_by
	if short_shadows:
		_light.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	else:
		_light.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	_light.shadow_bias = 0.03
	_light.light_specular = 0.08
	# Without shadows it takes no place among them, and the fire of the tower is seen from afar.
	_light.distance_fade_enabled = casts_shadows
	_light.distance_fade_begin = LAMP_FADE
	_light.distance_fade_shadow = LAMP_FADE
	_light.distance_fade_length = FADE_LENGTH
	add_child(_light)
	_build_sparks()
	_process(0.0)


func _process(delta: float) -> void:
	_time += delta
	level = level_at(_time, noise_seed, size.x)
	_light.light_energy = light_energy * level * share
	var moves := sway * sway_seen_from(_eye_distance())
	_light.position = Vector3.UP * heart_height + sway_at(_time, noise_seed, size.x) * moves
	_flame.set_shader_parameter(&"level", level)
	_flame.set_shader_parameter(&"clock", _time)
	_flame.set_shader_parameter(&"brightness", FLAME_SEEN / eye)
	_embers.set_shader_parameter(&"level", level)
	_embers.set_shader_parameter(&"clock", _time)
	# A log that settles throws a handful of sparks; the rest of the time one now and then.
	_sparks.amount_ratio = 0.12 + 0.88 * settling_at(_time, noise_seed)


## Colour and strength of what the fire throws around the room, for its layer of bounced light.
func glow() -> Vector3:
	var light := light_color.srgb_to_linear() * light_energy * GLOW * level * share
	return Vector3(light.r, light.g, light.b)


## Where the light comes from (world).
func heart() -> Vector3:
	return _light.global_position


## Strength of a fire `wide` metres across at `time` seconds, between 0.62 and 1.25: it breathes at
## its own pace, never twice the same, trembles a little and sinks when a log settles.
static func level_at(time: float, salt: int, wide: float) -> float:
	var pace := BREATH / sqrt(wide)
	var drift := FlickerLight.value_noise(time * 0.31, salt) - 0.5
	var turn := time * pace + drift * 2.2
	var depth := 0.35 + 0.65 * FlickerLight.value_noise(time * 0.7, salt + 7)
	# A puff swells slowly and leaves at once.
	var puff := pow(0.5 + 0.5 * sin(TAU * turn + 0.6 * sin(TAU * turn)), 1.3) - 0.45
	var tremble := FlickerLight.value_noise(time * 9.0, salt + 23) - 0.5
	var slow := FlickerLight.value_noise(time * 0.23, salt + 41) - 0.5
	var value := 0.98 + puff * depth * 0.20 + tremble * 0.07 + slow * 0.22
	return clampf(value - settling_at(time, salt) * 0.16, 0.62, 1.25)


## 0 most of the time, up to 1 for a moment when a log gives way.
static func settling_at(time: float, salt: int) -> float:
	return smoothstep(0.86, 0.98, FlickerLight.value_noise(time * 0.55, salt + 37))


## How far the heart of the fire has moved (m): a few centimetres, enough for the shadows to sway.
static func sway_at(time: float, salt: int, wide: float) -> Vector3:
	var pace := BREATH / sqrt(wide)
	return Vector3(
		(FlickerLight.value_noise(time * pace * 0.8, salt + 51) - 0.5) * 0.16 * wide,
		(FlickerLight.value_noise(time * pace, salt + 67) - 0.5) * 0.20 * wide,
		(FlickerLight.value_noise(time * pace * 0.7, salt + 83) - 0.5) * 0.12 * wide
	)


## Share of the sway left for an eye `distance` metres away.
static func sway_seen_from(distance: float) -> float:
	return 1.0 - smoothstep(SWAY_SEEN.x, SWAY_SEEN.y, distance)


func _eye_distance() -> float:
	var camera := get_viewport().get_camera_3d()
	return 0.0 if camera == null else camera.global_position.distance_to(global_position)


## Four fields that repeat, in one volume: flames, embers and smoke move in the same air.
func _noise() -> ImageTexture3D:
	var side := 48
	var fields: Array[FastNoiseLite] = []
	for i in 4:
		var field := FastNoiseLite.new()
		field.seed = noise_seed + i * 17
		field.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		field.frequency = 1.0 / 14.0
		field.fractal_octaves = 3
		fields.append(field)
	var stacks: Array[Array] = []
	for field in fields:
		stacks.append(field.get_seamless_image_3d(side, side, side, false, 0.25, true))
	var slices: Array[Image] = []
	for z in side:
		var bytes := PackedByteArray()
		bytes.resize(side * side * 4)
		for i in 4:
			var from: PackedByteArray = (stacks[i][z] as Image).get_data()
			for k in side * side:
				bytes[k * 4 + i] = from[k]
		slices.append(Image.create_from_data(side, side, false, Image.FORMAT_RGBA8, bytes))
	var volume := ImageTexture3D.new()
	volume.create(Image.FORMAT_RGBA8, side, side, side, false, slices)
	return volume


func _build_sparks() -> void:
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(size.x * 0.28, 0.02, size.z * 0.3)
	process.direction = Vector3.UP
	process.spread = 14.0
	process.initial_velocity_min = 0.7
	process.initial_velocity_max = 1.5
	# Hot air lifts them, and the draught of the hood never blows straight.
	process.gravity = Vector3(0.0, 0.35, 0.0)
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 1.3
	process.turbulence_noise_scale = 1.8
	process.scale_min = 0.3
	process.scale_max = 0.9
	var material := ShaderMaterial.new()
	material.shader = SPARK
	material.render_priority = 6
	var quad := QuadMesh.new()
	quad.size = Vector2(0.007, 0.028)
	quad.material = material
	_sparks = GPUParticles3D.new()
	_sparks.name = "Sparks"
	_sparks.amount = 18
	_sparks.lifetime = 1.3
	_sparks.randomness = 1.0
	_sparks.position.y = 0.08
	_sparks.process_material = process
	_sparks.draw_pass_1 = quad
	_sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sparks.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	_sparks.visibility_aabb = AABB(Vector3(-0.6, 0.0, -0.6), Vector3(1.2, 2.4, 1.2))
	add_child(_sparks)
