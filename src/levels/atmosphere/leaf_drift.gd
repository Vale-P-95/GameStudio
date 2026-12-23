## Leaves carried by the land's wind, around the camera: the particles stay in the world while
## the emitter follows the view, so they pass by as the player walks. Colours and amount come
## from the `atmosphere.leaves` block of the land's light presets. Hidden inside buildings.
## WindField adds it and tells it where the wind blows.
class_name LeafDrift
extends GPUParticles3D

const SHADER := preload("res://assets/art/shaders/vfx_leaf.gdshader")
## Half size of the box where leaves appear (m), and how far ahead of the camera it sits.
const BOX := Vector3(10.0, 2.0, 10.0)
const AHEAD := 8.0
const ABOVE := 1.0
const LEAF := Vector2(0.13, 0.18)
const LIFE := 7.0
## Leaves nearer to the camera than this (m) shrink away.
const NEAR_HIDE := 3.0
## Sideways speed of a leaf per unit of wind strength (m/s), and its fall (m/s).
const CARRY := 1.1
const FALL := 0.35


## `spec`: {"amount": int, "colors": [three "#RRGGBB"]}.
static func create(spec: Dictionary) -> LeafDrift:
	var drift := LeafDrift.new()
	drift.name = "LeafDrift"
	drift.amount = int(spec.get("amount", 24))
	drift.lifetime = LIFE
	drift.preprocess = LIFE
	drift.local_coords = false
	drift.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drift.visibility_aabb = AABB(-BOX * 3.0, BOX * 6.0)
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = BOX
	motion.spread = 20.0
	motion.gravity = Vector3.ZERO
	motion.turbulence_enabled = true
	motion.turbulence_noise_strength = 0.7
	motion.turbulence_noise_scale = 2.5
	motion.turbulence_influence_min = 0.05
	motion.turbulence_influence_max = 0.15
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.0))
	grow.add_point(Vector2(0.12, 1.0))
	grow.add_point(Vector2(0.85, 1.0))
	grow.add_point(Vector2(1.0, 0.0))
	var scale_curve := CurveTexture.new()
	scale_curve.curve = grow
	motion.scale_curve = scale_curve
	drift.process_material = motion
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("near_hide", NEAR_HIDE)
	var colors: Array = spec.get("colors", [])
	for i in mini(colors.size(), 3):
		material.set_shader_parameter(["color_a", "color_b", "color_c"][i], Color(colors[i]))
	var card := QuadMesh.new()
	card.size = LEAF
	card.material = material
	drift.draw_pass_1 = card
	drift.blow(Vector2.RIGHT, 1.0)
	return drift


## Sends new leaves downwind.
func blow(direction: Vector2, strength: float) -> void:
	var motion := process_material as ParticleProcessMaterial
	var velocity := Vector3(direction.x * CARRY * strength, -FALL, direction.y * CARRY * strength)
	motion.direction = velocity.normalized()
	motion.initial_velocity_min = velocity.length() * 0.7
	motion.initial_velocity_max = velocity.length() * 1.3


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var forward := -camera.global_basis.z
	var level := Vector3(forward.x, 0.0, forward.z).normalized()
	global_position = camera.global_position + level * AHEAD + Vector3.UP * ABOVE
	var world := get_parent()
	var visits: Variant = world.get("visits") if world != null else null
	visible = not (visits is InteriorVisits and visits.current_room != InteriorRoom.OUTSIDE)
