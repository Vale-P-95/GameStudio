## One-shot splash where something breaks the water: beads and torn sheets thrown up in a crown,
## lit by the sun, that fall back and are gone. Small under a running foot, tall under a fall.
##
## [codeblock]
## WaterSplash.spawn(player.get_parent(), where_on_the_surface, player.velocity, 1.0)
## [/codeblock]
class_name WaterSplash
extends GPUParticles3D

const LOOK := preload("res://assets/art/shaders/water_splash.gdshader")
const LIFE := 0.75
## Pieces of water in the smallest and in the largest splash.
const FEWEST := 20
const MOST := 80
## Side of a card before the size of its splash (m).
const CARD := 0.2

## Shared by every splash, so the shader is built once.
static var _card: QuadMesh


## Spawns a splash on the surface at `where`; `velocity` leans it, `strength` (0..1) sizes it.
static func spawn(parent: Node, where: Vector3, velocity: Vector3, strength: float) -> WaterSplash:
	var splash := burst(velocity, strength)
	parent.add_child(splash)
	splash.global_position = where
	splash.finished.connect(splash.queue_free)
	splash.restart()
	return splash


## The emitter of one splash, not yet in the tree.
static func burst(velocity: Vector3, strength: float) -> WaterSplash:
	var size := clampf(strength, 0.0, 1.0)
	var splash := WaterSplash.new()
	splash.amount = roundi(lerpf(FEWEST, MOST, size))
	splash.lifetime = LIFE
	splash.one_shot = true
	splash.explosiveness = 0.92
	splash.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	splash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	splash.process_material = _motion(velocity, size)
	splash.draw_pass_1 = _mesh()
	splash.visibility_aabb = AABB(Vector3(-2.5, -1.0, -2.5), Vector3(5.0, 4.0, 5.0))
	return splash


static func _mesh() -> QuadMesh:
	if _card == null:
		var look := ShaderMaterial.new()
		look.shader = LOOK
		# Over the water, which is see-through too and would cover what flies above it.
		look.render_priority = 2
		look.set_shader_parameter("flow_noise", ChimneySmoke.FLOW_NOISE)
		_card = QuadMesh.new()
		_card.size = Vector2.ONE * CARD
		_card.material = look
	return _card


static func _motion(velocity: Vector3, size: float) -> ParticleProcessMaterial:
	var flat := Vector3(velocity.x, 0.0, velocity.z).limit_length(6.0)
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	motion.emission_ring_axis = Vector3.UP
	motion.emission_ring_height = 0.02
	motion.emission_ring_radius = lerpf(0.1, 0.4, size)
	motion.emission_ring_inner_radius = motion.emission_ring_radius * 0.5
	motion.direction = (Vector3.UP + flat * 0.2).normalized()
	motion.spread = 32.0
	motion.initial_velocity_min = lerpf(0.8, 1.8, size)
	motion.initial_velocity_max = lerpf(2.0, 4.8, size)
	# Outward from the ring: the crown opens as it rises.
	motion.radial_velocity_min = lerpf(0.2, 0.5, size)
	motion.radial_velocity_max = lerpf(0.6, 1.6, size)
	motion.gravity = Vector3(0.0, -9.8, 0.0)
	motion.scale_min = lerpf(0.35, 0.6, size)
	motion.scale_max = lerpf(0.9, 2.2, size)
	return motion
