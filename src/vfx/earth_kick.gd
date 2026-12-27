## The earth a running foot throws up: crumbs that arc and fall back, and a little dust that hangs
## behind. A few emitters taken in turn, made once: a step builds nothing.
##
## [codeblock]
## kick.step(foot, player.velocity, GroundUnderfoot.at(land, foot), 1.0)
## [/codeblock]
class_name EarthKick
extends Node3D

const DUST_SHADER := preload("res://assets/art/shaders/earth_dust.gdshader")
## Steps that can be in the air together.
const POOL := 3
const DUST := 14
const CRUMBS := 18
const DUST_LIFE := 1.1
const CRUMB_LIFE := 0.5
## Side of a wisp of dust, and of a crumb, before their own scale (m).
const WISP := 0.62
const CRUMB := 0.022
## The crumbs come from under the dry skin of the ground: darker than its dust.
const CRUMB_SHADE := 0.7
## Fine dust in the sun is paler than the ground it comes from.
const PALER := 0.16

static var _crumb_mesh: Mesh
static var _wisp_mesh: Mesh

var _dust: Array[GPUParticles3D] = []
var _crumbs: Array[GPUParticles3D] = []
var _next := 0


func _init() -> void:
	for i in POOL:
		_dust.append(make_dust())
		_crumbs.append(make_crumbs())
		add_child(_dust[i])
		add_child(_crumbs[i])


## A foot pushes off at `at`, in world space. `soil` comes from GroundUnderfoot, `strength` (0..1)
## from the pace.
func step(at: Vector3, velocity: Vector3, soil: Dictionary, strength: float) -> void:
	var dust := float(soil.get("dust", 0.0)) * strength
	var crumbs := float(soil.get("crumbs", 0.0)) * strength
	if dust < 0.05 and crumbs < 0.05:
		return
	var back := -Vector3(velocity.x, 0.0, velocity.z).normalized()
	var color: Color = soil["color"]
	_burst(
		_dust[_next], at + Vector3.UP * 0.05, back + Vector3.UP * 0.9, dust, color.lightened(PALER)
	)
	var clod := Color(color.r * CRUMB_SHADE, color.g * CRUMB_SHADE, color.b * CRUMB_SHADE)
	_burst(_crumbs[_next], at + Vector3.UP * 0.02, back + Vector3.UP * 1.5, crumbs, clod)
	_next = (_next + 1) % POOL


static func _burst(
	cloud: GPUParticles3D, at: Vector3, way: Vector3, amount: float, color: Color
) -> void:
	if amount < 0.05:
		return
	var motion := cloud.process_material as ParticleProcessMaterial
	motion.direction = way.normalized()
	# The material turns its colour to linear, the shaders of dust and crumbs wait for sRGB.
	motion.color = color.linear_to_srgb()
	cloud.amount_ratio = clampf(amount, 0.0, 1.0)
	cloud.global_position = at
	cloud.restart()


static func make_dust() -> GPUParticles3D:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = 0.09
	motion.spread = 38.0
	motion.initial_velocity_min = 0.35
	motion.initial_velocity_max = 1.6
	motion.gravity = Vector3(0.0, -0.35, 0.0)
	motion.damping_min = 1.2
	motion.damping_max = 2.0
	motion.scale_min = 0.5
	motion.scale_max = 1.5
	motion.scale_curve = _curve([0.45, 0.85, 1.0])
	motion.color_ramp = _ramp([0.0, 0.1, 0.45, 1.0], [0.0, 0.46, 0.28, 0.0])
	var cloud := _emitter(motion, DUST, DUST_LIFE)
	cloud.draw_pass_1 = _wisp()
	return cloud


static func make_crumbs() -> GPUParticles3D:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = 0.06
	motion.spread = 34.0
	motion.initial_velocity_min = 0.9
	motion.initial_velocity_max = 2.3
	motion.gravity = Vector3(0.0, -9.8, 0.0)
	motion.scale_min = 0.5
	motion.scale_max = 1.8
	motion.scale_curve = _curve([1.0, 1.0, 0.2])
	motion.color_ramp = _ramp([0.0, 1.0], [1.0, 1.0])
	var cloud := _emitter(motion, CRUMBS, CRUMB_LIFE)
	cloud.draw_pass_1 = _crumb()
	return cloud


static func _emitter(motion: ParticleProcessMaterial, count: int, life: float) -> GPUParticles3D:
	var cloud := GPUParticles3D.new()
	cloud.amount = count
	cloud.lifetime = life
	cloud.one_shot = true
	cloud.emitting = false
	cloud.explosiveness = 0.9
	cloud.process_material = motion
	cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cloud.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	cloud.visibility_aabb = AABB(Vector3(-1.5, -0.5, -1.5), Vector3(3.0, 2.0, 3.0))
	return cloud


static func _wisp() -> Mesh:
	if _wisp_mesh != null:
		return _wisp_mesh
	var look := ShaderMaterial.new()
	look.shader = DUST_SHADER
	look.set_shader_parameter("flow_noise", ChimneySmoke.FLOW_NOISE)
	look.set_shader_parameter("life_time", DUST_LIFE)
	var card := QuadMesh.new()
	card.size = Vector2.ONE * WISP
	card.material = look
	_wisp_mesh = card
	return _wisp_mesh


## An uneven lump of a few faces, shared by every crumb.
static func _crumb() -> Mesh:
	if _crumb_mesh != null:
		return _crumb_mesh
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.roughness = 1.0
	look.metallic_specular = 0.1
	var lump := SphereMesh.new()
	lump.radius = CRUMB * 0.5
	lump.height = CRUMB * 0.7
	lump.radial_segments = 5
	lump.rings = 2
	lump.material = look
	_crumb_mesh = lump
	return _crumb_mesh


static func _curve(values: Array[float]) -> CurveTexture:
	var curve := Curve.new()
	for i in values.size():
		curve.add_point(Vector2(float(i) / (values.size() - 1), values[i]))
	var texture := CurveTexture.new()
	texture.curve = curve
	return texture


static func _ramp(stops: Array[float], alphas: Array[float]) -> GradientTexture1D:
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array(stops)
	var colors := PackedColorArray()
	for alpha in alphas:
		colors.append(Color(1.0, 1.0, 1.0, alpha))
	fade.colors = colors
	var texture := GradientTexture1D.new()
	texture.gradient = fade
	return texture
