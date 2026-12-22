class_name SkidDust
extends GPUParticles3D
## One-shot puff of dust under Wren's feet when she brakes hard out of a
## sprint; frees itself when the last mote is gone.
##
## [codeblock]
## SkidDust.spawn(player.get_parent(), player.global_position, player.velocity)
## [/codeblock]

const AMOUNT := 40
const LIFE := 0.6
const COLOR := Color(0.78, 0.7, 0.56, 0.75)


## Spawns a puff at `where`, thrown the way Wren was going (`velocity`).
static func spawn(parent: Node, where: Vector3, velocity: Vector3) -> SkidDust:
	var dust := SkidDust.new()
	dust.amount = AMOUNT
	dust.lifetime = LIFE
	dust.one_shot = true
	dust.explosiveness = 0.85
	dust.process_material = _motion(velocity)
	var quad := QuadMesh.new()
	quad.size = Vector2(0.34, 0.34)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.vertex_color_use_as_albedo = true
	material.albedo_texture = _soft_dot()
	quad.material = material
	dust.draw_pass_1 = quad
	parent.add_child(dust)
	dust.global_position = where + Vector3.UP * 0.1
	dust.finished.connect(dust.queue_free)
	dust.restart()
	return dust


static func _motion(velocity: Vector3) -> ParticleProcessMaterial:
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = 0.25
	motion.direction = (flat.normalized() + Vector3.UP * 0.6).normalized()
	motion.spread = 40.0
	motion.initial_velocity_min = 0.8
	motion.initial_velocity_max = 2.4
	motion.gravity = Vector3(0.0, -1.2, 0.0)
	motion.damping_min = 1.5
	motion.damping_max = 2.5
	motion.scale_min = 0.6
	motion.scale_max = 1.8
	var fade := Gradient.new()
	fade.set_color(0, COLOR)
	fade.set_color(1, Color(COLOR, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	motion.color_ramp = ramp
	return motion


static func _soft_dot() -> GradientTexture2D:
	var gradient := Gradient.new()
	gradient.set_color(0, Color.WHITE)
	gradient.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 32
	texture.height = 32
	return texture
