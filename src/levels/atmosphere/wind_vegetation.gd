## Gives the vegetation of a LandDressing the sway of the shared wind. It rebuilds only the
## material of each surface, keeping texture, colour and roughness of the source material, so
## the rules with `"textured": true` look the same. Rocks and stumps stay still.
class_name WindVegetation
extends RefCounted

const SHADER := preload("res://assets/art/shaders/storybook_vegetation.gdshader")
## Name of a mesh file (or rule shape) and the sway of its tip in metres at strength 1.
const SWAY := {
	"reed": 0.14,
	"grass": 0.1,
	"fern": 0.08,
	"tree": 0.22,
	"cedar": 0.18,
	"alder": 0.22,
	"willow": 0.3,
}


## Sway amplitude of a rule id (its MultiMesh name), 0 when the rule is not a plant.
static func amplitude_for(rule_id: String) -> float:
	var id := rule_id.to_lower()
	if "stump" in id or "log" in id or "rock" in id:
		return 0.0
	for key: String in SWAY:
		if key in id:
			return SWAY[key]
	return 0.0


## Applies the sway to every plant MultiMesh under `dressing`, and to its ink outline.
static func apply(dressing: Node) -> int:
	var count := 0
	for child in dressing.get_children():
		var instance := child as MultiMeshInstance3D
		if instance == null or instance.name.ends_with("_outline"):
			continue
		# A rule with its own wind material already follows `wind_field`: leave it alone.
		if instance.material_override is ShaderMaterial:
			continue
		# The trees of TreeLibrary sway with their own shaders.
		var paint := instance.multimesh.mesh.surface_get_material(0)
		if instance.material_override == null and paint is ShaderMaterial:
			continue
		# A rule split in cells names its nodes <id>_<x>_<z> and keeps the id as metadata.
		var amplitude := amplitude_for(String(instance.get_meta("rule_id", instance.name)))
		if amplitude <= 0.0:
			continue
		var height := maxf(instance.multimesh.mesh.get_aabb().end.y, 0.1)
		_sway(instance, amplitude, height)
		var outline := dressing.get_node_or_null("%s_outline" % instance.name)
		if outline is MultiMeshInstance3D:
			var material := (outline as MultiMeshInstance3D).material_override as ShaderMaterial
			if material != null:
				material.set_shader_parameter("sway_amplitude", amplitude)
				material.set_shader_parameter("mesh_height", height)
		count += 1
	return count


static func _sway(instance: MultiMeshInstance3D, amplitude: float, height: float) -> void:
	var mesh := instance.multimesh.mesh.duplicate() as Mesh
	var override := instance.material_override as BaseMaterial3D
	for i in mesh.get_surface_count():
		var source := override if override != null else mesh.surface_get_material(i)
		mesh.surface_set_material(i, make_material(source as BaseMaterial3D, amplitude, height))
	instance.multimesh.mesh = mesh
	instance.material_override = null


## The vegetation material that looks like `source` (null: white, matte) and sways.
static func make_material(
	source: BaseMaterial3D, amplitude: float, height: float
) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("sway_amplitude", amplitude)
	material.set_shader_parameter("mesh_height", height)
	if source == null:
		return material
	material.set_shader_parameter("albedo_color", source.albedo_color)
	material.set_shader_parameter("roughness", source.roughness)
	if source.albedo_texture != null:
		material.set_shader_parameter("albedo_tex", source.albedo_texture)
	if source.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		material.set_shader_parameter("use_alpha_scissor", true)
		material.set_shader_parameter("alpha_threshold", source.alpha_scissor_threshold)
	return material
