## Earth thrown up from the forest floor once: clods that fall back, crumbs of rotten bark, and
## a low cloud of dust that opens and thins out. `strength` 1 is the landing of a one ton body.
class_name EarthBurst
extends Node3D

const CLODS := 46
const PUFFS := 26
const EARTH: Array[Color] = [Color("2b1d12"), Color("3f2c1b"), Color("58402a"), Color("6d4a2c")]
const DUST := Color(0.38, 0.31, 0.22, 0.3)

var strength := 1.0

var _clods: GPUParticles3D
var _dust: GPUParticles3D


func _init(how_strong := 1.0) -> void:
	strength = how_strong


func _ready() -> void:
	_clods = _emitter(CLODS, 1.5, _clod_way(), _clod_mesh())
	_dust = _emitter(PUFFS, 1.9, _dust_way(), _puff_mesh())
	_dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func throw_up() -> void:
	_clods.restart()
	_dust.restart()


## Throws one at `point` and forgets it.
static func at(parent: Node, point: Vector3, how_strong: float) -> void:
	var burst := EarthBurst.new(how_strong)
	parent.add_child(burst)
	burst.global_position = point
	burst.throw_up()
	burst._dust.finished.connect(burst.queue_free)


func _emitter(amount: int, life: float, way: ParticleProcessMaterial, mesh: Mesh) -> GPUParticles3D:
	var out := GPUParticles3D.new()
	out.emitting = false
	out.one_shot = true
	out.explosiveness = 0.96
	out.amount = amount
	out.lifetime = life
	out.process_material = way
	out.draw_pass_1 = mesh
	out.visibility_aabb = AABB(Vector3(-6.0, -2.0, -6.0), Vector3(12.0, 8.0, 12.0))
	add_child(out)
	return out


func _clod_way() -> ParticleProcessMaterial:
	var way := ParticleProcessMaterial.new()
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	way.emission_sphere_radius = 0.55 * strength
	way.direction = Vector3.UP
	way.spread = 58.0
	way.initial_velocity_min = 1.4 * strength
	way.initial_velocity_max = 5.4 * strength
	way.gravity = Vector3(0.0, -9.8, 0.0)
	way.angular_velocity_min = -300.0
	way.angular_velocity_max = 300.0
	way.particle_flag_rotate_y = true
	way.scale_min = 0.25
	way.scale_max = 1.25
	var shades := Gradient.new()
	shades.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	shades.offsets = [0.0, 0.3, 0.6, 0.85]
	shades.colors = PackedColorArray(EARTH)
	var ramp := GradientTexture1D.new()
	ramp.gradient = shades
	way.color_initial_ramp = ramp
	return way


func _clod_mesh() -> Mesh:
	# Few sides: a clod, not a marble.
	var mesh := SphereMesh.new()
	mesh.radius = 0.055
	mesh.height = 0.085
	mesh.radial_segments = 6
	mesh.rings = 3
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1.0
	mesh.material = paint
	return mesh


func _dust_way() -> ParticleProcessMaterial:
	var way := ParticleProcessMaterial.new()
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	way.emission_ring_axis = Vector3.UP
	way.emission_ring_radius = 0.9 * strength
	way.emission_ring_inner_radius = 0.2
	way.emission_ring_height = 0.15
	way.direction = Vector3.UP
	way.spread = 50.0
	way.initial_velocity_min = 0.3
	way.initial_velocity_max = 1.2 * strength
	way.radial_velocity_min = 1.4 * strength
	way.radial_velocity_max = 3.0 * strength
	way.gravity = Vector3(0.0, 0.15, 0.0)
	way.damping_min = 2.0
	way.damping_max = 3.2
	way.angle_min = -180.0
	way.angle_max = 180.0
	way.scale_min = 0.6 * strength
	way.scale_max = 1.5 * strength
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.35))
	grow.add_point(Vector2(0.35, 0.8))
	grow.add_point(Vector2(1.0, 1.0))
	var growth := CurveTexture.new()
	growth.curve = grow
	way.scale_curve = growth
	var fade := Gradient.new()
	fade.offsets = [0.0, 0.12, 1.0]
	fade.colors = [Color(DUST, 0.0), DUST, Color(DUST, 0.0)]
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	way.color_ramp = ramp
	return way


func _puff_mesh() -> Mesh:
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * 1.3
	var paint := StandardMaterial3D.new()
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.albedo_texture = SkidDust._soft_dot()
	paint.roughness = 1.0
	paint.proximity_fade_enabled = true
	paint.proximity_fade_distance = 0.5
	quad.material = paint
	return quad
