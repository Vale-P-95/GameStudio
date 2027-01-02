## Rain over a land: streaks that fall around the camera and slant with the wind, and a full
## screen pass that makes the ground wet. DayNightCycle creates it for the presets listed in
## `day_cycle.rain` and sets how hard it rains.
class_name RainWeather
extends Node3D

const RAIN_SHADER := preload("res://assets/art/shaders/storybook_rain.gdshader")
const WET_SHADER := preload("res://assets/art/shaders/storybook_wet.gdshader")
## Streaks at full rain.
const DROPS := 3000
## Half size of the box of rain around the camera (m).
const REACH := 18.0
const FALL_SPEED := 17.0
const BED := "res://audio/ambience/amb_forest_rain_01.ogg"
const DRIZZLE_BEDS: Array[String] = [
	"res://audio/ambience/amb_rain_drizzle_01.ogg", "res://audio/ambience/amb_rain_drizzle_02.ogg"
]
const INDOOR_BED := "res://audio/ambience/amb_rain_indoor_01.ogg"
## A paved city joins this group: there the rain falls on stone.
const STONE_GROUP := &"rain_on_stone"
const STONE_DRIZZLE := "res://audio/ambience/amb_rain_stone_light_01.ogg"
const STONE_BEDS: Array[String] = [
	"res://audio/ambience/amb_rain_stone_01.ogg", "res://audio/ambience/amb_rain_stone_02.ogg"
]
## Lighter than this it is a drizzle.
const DRIZZLE_UNDER := 0.45
const THUNDER_NEAR := "res://audio/sfx/sfx_thunder_near_%02d.wav"
## Share of the strikes that fall close by.
const NEAR_CHANCE := 0.25
const THUNDER := "res://audio/sfx/sfx_thunder_far_%02d.wav"
## Level of the rain bed at full storm (dB).
const BED_DB := -3.0
## Above this amount the storm also thunders, after a pause in this range (s).
const THUNDER_FROM := 0.5
const THUNDER_PAUSE := Vector2(14.0, 40.0)
## Seconds between the lightning and its thunder, and the energy of the flash.
const BOLT_DELAY := Vector2(0.6, 2.5)
const BOLT_ENERGY := 2.2

## 0 is dry, 1 is a storm (`set_amount`).
var amount: float:
	get:
		return _amount
	set(value):
		if value != _amount:
			set_amount(value)
var _drops: GPUParticles3D
var _wet: MeshInstance3D
var _bed := AudioStreamPlayer.new()
var _thunder := AudioStreamPlayer.new()
var _amount := 0.0
var _until_thunder := THUNDER_PAUSE.x
var _bolt := DirectionalLight3D.new()
var _near := AudioStreamPlayer.new()
var _indoors := false
var _drizzle := 0


func _init() -> void:
	name = "RainWeather"
	_drops = _make_drops()
	add_child(_drops)
	_wet = _make_wet_pass()
	add_child(_wet)
	_add_sounds()
	_bolt.name = "Lightning"
	_bolt.light_color = Color(0.82, 0.86, 1.0)
	_bolt.light_energy = 0.0
	# A second sun is worked out on every pixel, even with no energy: only the flash needs it.
	_bolt.visible = false
	_bolt.rotation_degrees = Vector3(-55.0, 30.0, 0.0)
	_bolt.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(_bolt)
	set_amount(0.0)


func _process(delta: float) -> void:
	_storm(delta)
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		_drops.global_position = camera.global_position + Vector3.UP * 9.0


## 0 is dry, 1 is a storm.
func set_amount(value: float) -> void:
	var raining := value > 0.01
	visible = raining
	set_process(raining)
	_drops.emitting = raining
	_drops.amount_ratio = clampf(value, 0.0, 1.0)
	(_wet.material_override as ShaderMaterial).set_shader_parameter("wetness", value)
	_amount = value
	_pick_bed()
	_bed.volume_db = BED_DB + linear_to_db(clampf(value, 0.01, 1.0))
	if not is_inside_tree():
		return
	if not raining:
		_drizzle = 1 - _drizzle
	if raining and not _bed.playing:
		_bed.play()
	elif not raining:
		_bed.stop()


## For a land that wets its own surfaces: other streaks, of `size` (m) and falling at `speed` (m/s),
## and no wet pass over the screen.
func wear(streak: Material, size: Vector2, count: int, speed: float) -> void:
	var quad := _drops.draw_pass_1 as QuadMesh
	quad.size = size
	quad.material = streak
	_drops.amount = count
	var motion := _drops.process_material as ParticleProcessMaterial
	motion.initial_velocity_min = speed * 0.85
	motion.initial_velocity_max = speed
	# Slower drops need longer to go through the box around the camera.
	_drops.lifetime = FALL_SPEED / speed
	_drops.preprocess = _drops.lifetime
	_wet.visible = false


## Under a roof the rain is heard on the house, not in the open.
func set_indoors(inside: bool) -> void:
	_indoors = inside
	_pick_bed()


func _pick_bed() -> void:
	var stone := is_inside_tree() and get_tree().get_first_node_in_group(STONE_GROUP) != null
	var path := bed_path(_indoors, stone, _amount, _drizzle)
	if _bed.stream != null and _bed.stream.resource_path == path:
		return
	var bed: AudioStreamOggVorbis = load(path)
	bed.loop = true
	var was_playing := _bed.playing
	_bed.stream = bed
	if was_playing:
		_bed.play()


## The loop for this weather; `turn` alternates the takes from shower to shower.
static func bed_path(indoors: bool, stone: bool, amount: float, turn: int) -> String:
	if indoors:
		return INDOOR_BED
	if amount < DRIZZLE_UNDER:
		return STONE_DRIZZLE if stone else DRIZZLE_BEDS[turn]
	return STONE_BEDS[turn] if stone else BED


func _ready() -> void:
	# Visits to houses tell the hush group when Wren goes in and out.
	add_to_group(CreatureVoice.HUSH_GROUP)
	_pick_bed()
	if _amount > 0.01:
		_bed.play()


func _add_sounds() -> void:
	var bed: AudioStreamOggVorbis = load(BED)
	bed.loop = true
	_bed.name = "Bed"
	_bed.stream = bed
	_bed.bus = &"Rain"
	add_child(_bed)
	var rolls := AudioStreamRandomizer.new()
	for take in 3:
		rolls.add_stream(-1, load(THUNDER % (take + 1)))
	_thunder.name = "Thunder"
	_thunder.stream = rolls
	_thunder.bus = &"Rain"
	add_child(_thunder)
	_near.name = "ThunderNear"
	_near.stream = Sfx.takes(THUNDER_NEAR)
	_near.bus = &"Rain"
	add_child(_near)


func _storm(delta: float) -> void:
	if _amount < THUNDER_FROM or _thunder.playing:
		return
	_until_thunder -= delta
	if _until_thunder <= 0.0:
		_until_thunder = randf_range(THUNDER_PAUSE.x, THUNDER_PAUSE.y)
		_strike()


## A double flash, then the thunder. No flash for players who asked for none.
func _strike() -> void:
	if not is_inside_tree():
		return
	if not GameSession.accessibility.reduce_flashing:
		_bolt.visible = true
		var flash := create_tween()
		for peak: float in [1.0, 0.6]:
			flash.tween_property(_bolt, "light_energy", BOLT_ENERGY * peak, 0.04)
			flash.tween_property(_bolt, "light_energy", 0.0, 0.14)
		flash.tween_callback(_bolt.hide)
	var close := randf() < NEAR_CHANCE
	var delay := 0.15 if close else randf_range(BOLT_DELAY.x, BOLT_DELAY.y)
	await get_tree().create_timer(delay).timeout
	(_near if close else _thunder).play()


static func _make_drops() -> GPUParticles3D:
	var particles := GPUParticles3D.new()
	particles.amount = DROPS
	particles.lifetime = 1.0
	particles.preprocess = 1.0
	particles.local_coords = false
	particles.visibility_aabb = AABB(Vector3(-60, -30, -60), Vector3(120, 60, 120))
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Vector3(REACH, 1.0, REACH)
	motion.direction = Vector3(0.15, -1.0, 0.05)
	motion.spread = 2.0
	motion.initial_velocity_min = FALL_SPEED * 0.85
	motion.initial_velocity_max = FALL_SPEED
	motion.gravity = Vector3.ZERO
	motion.particle_flag_align_y = true
	particles.process_material = motion
	var streak := QuadMesh.new()
	streak.size = Vector2(0.012, 0.55)
	var material := ShaderMaterial.new()
	material.shader = RAIN_SHADER
	streak.material = material
	particles.draw_pass_1 = streak
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return particles


static func _make_wet_pass() -> MeshInstance3D:
	var pass_mesh := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	pass_mesh.mesh = quad
	pass_mesh.extra_cull_margin = 16384.0
	pass_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var noise := FastNoiseLite.new()
	noise.seed = 23
	noise.frequency = 0.02
	var texture := NoiseTexture2D.new()
	texture.seamless = true
	texture.noise = noise
	var material := ShaderMaterial.new()
	material.shader = WET_SHADER
	material.render_priority = -99
	material.set_shader_parameter("puddle_noise", texture)
	pass_mesh.material_override = material
	return pass_mesh
