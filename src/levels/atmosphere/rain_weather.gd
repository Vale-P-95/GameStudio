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

var _drops: GPUParticles3D
var _wet: MeshInstance3D


func _init() -> void:
	name = "RainWeather"
	_drops = _make_drops()
	add_child(_drops)
	_wet = _make_wet_pass()
	add_child(_wet)
	set_amount(0.0)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		_drops.global_position = camera.global_position + Vector3.UP * 9.0


## 0 is dry, 1 is a storm.
func set_amount(amount: float) -> void:
	var raining := amount > 0.01
	visible = raining
	set_process(raining)
	_drops.emitting = raining
	_drops.amount_ratio = clampf(amount, 0.0, 1.0)
	(_wet.material_override as ShaderMaterial).set_shader_parameter("wetness", amount)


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
