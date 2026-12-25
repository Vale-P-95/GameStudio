## Paints a creature so that its colours live in the shade as those of the land do
## (assets/art/shaders/creature_paint.gdshaderinc). One material for every creature: textures,
## relief, shine and the line of ink are those of the model. Wings that let light through and
## lights keep the material of the model.
class_name CreaturePaint

const CLOSED := preload("res://assets/art/shaders/creature_paint.gdshader")
const THIN := preload("res://assets/art/shaders/creature_paint_thin.gdshader")


## Call it after CreatureInk.apply, which leaves the line as the next pass that is kept here.
static func apply(model: Node3D) -> void:
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null:
			continue
		for surface in mesh.mesh.get_surface_count():
			var plain := mesh.get_active_material(surface) as BaseMaterial3D
			if takes_paint(plain):
				mesh.set_surface_override_material(surface, painted(plain))


static func takes_paint(material: BaseMaterial3D) -> bool:
	return (
		material != null
		and not material.emission_enabled
		and material.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
		and material.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED
	)


## The same surface as `plain` under the light of the storybook.
static func painted(plain: BaseMaterial3D) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.resource_name = plain.resource_name
	paint.shader = THIN if plain.cull_mode == BaseMaterial3D.CULL_DISABLED else CLOSED
	paint.next_pass = plain.next_pass
	paint.set_shader_parameter(&"tint", plain.albedo_color)
	paint.set_shader_parameter(&"roughness", plain.roughness)
	paint.set_shader_parameter(&"relief", plain.normal_scale)
	if plain.albedo_texture != null:
		paint.set_shader_parameter(&"skin_tex", plain.albedo_texture)
	if plain.normal_enabled and plain.normal_texture != null:
		paint.set_shader_parameter(&"relief_tex", plain.normal_texture)
	if plain.roughness_texture != null:
		paint.set_shader_parameter(&"orm_tex", plain.roughness_texture)
		paint.set_shader_parameter(&"occlusion", 1.0 if plain.ao_enabled else 0.0)
	return paint


## Multiplies the colours of the whole body, as for an old or a pale animal.
static func tint(model: Node3D, color: Color) -> void:
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.get_surface_override_material_count():
			var paint := mesh.get_surface_override_material(surface) as ShaderMaterial
			if (
				paint != null
				and (paint.shader in [CLOSED, THIN] or LivingBody.is_paint(paint.shader))
			):
				paint.set_shader_parameter(&"tint", color)
