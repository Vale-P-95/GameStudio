## Leaves shaken off the branches overhead: they let go all at once, then rock down slowly
## until the ground hides them. Used by the Wild Man when he pounds his club.
class_name LeafFall
extends GPUParticles3D

const AMOUNT := 420
const LIFETIME := 5.5
## The crown they come from: half its size, and the height of its middle (m).
const CROWN := Vector3(6.5, 1.9, 6.5)
const CROWN_HEIGHT := 5.2
## Woods of Stillmere (design/art/stillmere-bibbia-visiva.md, section 2), with a few dry ones.
const COLORS: Array[Color] = [
	Color("4f6b3f"), Color("8fa85a"), Color("6f8a45"), Color("a98a3c"), Color("6b5236")
]
const LEAF := Vector2(0.075, 0.13)
## Outline of a leaf from the stalk to the tip: share of its length, share of its half width.
const BLADE: Array[Vector2] = [
	Vector2(-0.22, 0.05),
	Vector2(0.0, 0.07),
	Vector2(0.10, 0.55),
	Vector2(0.24, 0.92),
	Vector2(0.30, 0.82),
	Vector2(0.44, 1.0),
	Vector2(0.51, 0.80),
	Vector2(0.65, 0.78),
	Vector2(0.72, 0.56),
	Vector2(0.86, 0.36),
	Vector2(1.0, 0.0),
]
const RIB_SHADE := Color(0.62, 0.6, 0.55)


func _ready() -> void:
	emitting = false
	one_shot = true
	amount = AMOUNT
	lifetime = LIFETIME
	explosiveness = 0.86
	position.y = CROWN_HEIGHT
	visibility_aabb = AABB(Vector3(-11.0, -8.0, -11.0), Vector3(22.0, 11.0, 22.0))
	process_material = _way_down()
	draw_pass_1 = _leaf()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func shake_down() -> void:
	restart()


static func _way_down() -> ParticleProcessMaterial:
	var way := ParticleProcessMaterial.new()
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	way.emission_box_extents = CROWN
	way.direction = Vector3.DOWN
	way.spread = 28.0
	way.initial_velocity_min = 1.2
	way.initial_velocity_max = 2.6
	# Weight and air even out: a leaf does not go faster and faster.
	way.gravity = Vector3(0.0, -1.5, 0.0)
	way.damping_min = 1.4
	way.damping_max = 1.7
	way.turbulence_enabled = true
	way.turbulence_noise_strength = 1.6
	way.turbulence_noise_scale = 2.4
	way.turbulence_influence_min = 0.05
	way.turbulence_influence_max = 0.13
	way.particle_flag_rotate_y = true
	way.angle_min = -180.0
	way.angle_max = 180.0
	way.angular_velocity_min = -160.0
	way.angular_velocity_max = 160.0
	way.scale_min = 0.7
	way.scale_max = 1.5
	var shades := Gradient.new()
	shades.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	shades.offsets = PackedFloat32Array([0.0, 0.3, 0.55, 0.8, 0.92])
	shades.colors = PackedColorArray(COLORS)
	var picked := GradientTexture1D.new()
	picked.gradient = shades
	way.color_initial_ramp = picked
	var size := Curve.new()
	size.add_point(Vector2(0.0, 0.0))
	size.add_point(Vector2(0.03, 1.0))
	size.add_point(Vector2(0.9, 1.0))
	size.add_point(Vector2(1.0, 0.0))
	var fade := CurveTexture.new()
	fade.curve = size
	way.scale_curve = fade
	return way


## A small leaf: toothed edge, blade folded along the rib and curled at the tip, dark rib and
## stalk. It lies at a slant so that it catches the light as it turns.
static func _leaf() -> ArrayMesh:
	var tilt := Basis(Vector3.RIGHT, 0.55)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side: float in [-1.0, 1.0]:
		for step in BLADE.size() - 1:
			var rib_a := _blade_point(step, 0.0)
			var rib_b := _blade_point(step + 1, 0.0)
			var edge_a := _blade_point(step, side)
			var edge_b := _blade_point(step + 1, side)
			for tri: Array in [[rib_a, edge_a, edge_b], [rib_a, edge_b, rib_b]]:
				var normal := (tri[1] - tri[0]).cross(tri[2] - tri[0]) as Vector3
				if normal.length_squared() < 1e-14:
					continue
				normal = normal.normalized() * (1.0 if normal.y > 0.0 else -1.0)
				for corner: Vector3 in tri:
					var on_rib := absf(corner.x) < 1e-5
					tool.set_color(RIB_SHADE if on_rib else Color.WHITE)
					tool.set_normal(tilt * normal)
					tool.add_vertex(tilt * corner)
	var mesh := tool.commit()
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.roughness = 0.9
	paint.backlight_enabled = true
	paint.backlight = Color(0.25, 0.3, 0.12)
	mesh.surface_set_material(0, paint)
	return mesh


## Point `step` of BLADE on the rib (side 0) or on one of the two edges.
static func _blade_point(step: int, side: float) -> Vector3:
	var along := BLADE[step].x
	var wide := BLADE[step].y * LEAF.x * 0.5
	var curl := LEAF.y * 0.22 * along * along
	return Vector3(side * wide, wide * 0.45 * absf(side) - curl, (along - 0.5) * LEAF.y)
