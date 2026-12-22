## Cloud shadows over a land: a full screen quad with `storybook_cloud_shadows.gdshader`.
## DayNightCycle creates it and sets its strength with the height of the sun.
class_name CloudShadows
extends MeshInstance3D

const SHADER := preload("res://assets/art/shaders/storybook_cloud_shadows.gdshader")
## Darkening under a cloud with a high sun.
const MAX_STRENGTH := 0.6


func _init() -> void:
	name = "CloudShadows"
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	mesh = quad
	# Never culled: the shader places the quad on the screen, wherever the camera is.
	extra_cull_margin = 16384.0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var noise := FastNoiseLite.new()
	noise.seed = 11
	noise.frequency = 0.012
	noise.fractal_octaves = 3
	var texture := NoiseTexture2D.new()
	texture.width = 256
	texture.height = 256
	texture.seamless = true
	texture.noise = noise
	var material := ShaderMaterial.new()
	material.shader = SHADER
	# Before the other transparent surfaces, which draw over the shaded land.
	material.render_priority = -100
	material.set_shader_parameter("cloud_noise", texture)
	material_override = material


## `sun` is 0 (night, dawn) to 1 (high sun): no cloud shadows without a sun to cast them.
func set_sky(sun: float, coverage: float) -> void:
	var material := material_override as ShaderMaterial
	material.set_shader_parameter("strength", MAX_STRENGTH * sun)
	material.set_shader_parameter("cloud_coverage", coverage)
	visible = sun > 0.01
