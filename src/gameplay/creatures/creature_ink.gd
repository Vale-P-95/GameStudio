## The thin sepia line around a creature, as on the villagers and the leprechaun
## (design/art/art-direction.md, D-049). It is a second pass of the body's own material, so it
## follows the skeleton. Eyes, mouth, wings and lights have no line: it would blacken them.
class_name CreatureInk

const SHADER := preload("res://assets/art/shaders/creature_ink.gdshader")
## Line width in metres of the world for each metre of body height: a small creature is seen
## from close and a boss from far, and the line must look the same on both.
const WIDTH_PER_METRE := 0.0009
const WIDTH_MIN := 0.0008
const WIDTH_MAX := 0.0035
## Growth for each metre from the camera and its limit, so the line stays thinner than a stroke.
const DISTANCE_GAIN := 0.0004
const FAR_WIDTH := 0.012
## Parts of the material names that never have a line.
const BARE: Array[String] = ["Occhi", "Bocca", "Ala", "Splendor", "Catino"]


## Draws the line on every body mesh under `model`.
static func apply(model: Node3D) -> void:
	var width := width_for(_height(model))
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null:
			continue
		for surface in mesh.mesh.get_surface_count():
			var material := mesh.get_active_material(surface) as BaseMaterial3D
			if takes_line(material):
				# On a copy: the imported material is shared with every other user of the model.
				var inked := material.duplicate() as BaseMaterial3D
				inked.next_pass = _line(width, material.albedo_texture)
				mesh.set_surface_override_material(surface, inked)


static func _line(width: float, skin: Texture2D) -> ShaderMaterial:
	var line := ShaderMaterial.new()
	line.shader = SHADER
	line.set_shader_parameter(&"width", width)
	line.set_shader_parameter(&"distance_gain", DISTANCE_GAIN)
	line.set_shader_parameter(&"max_width", FAR_WIDTH)
	if skin != null:
		line.set_shader_parameter(&"skin", skin)
	return line


static func width_for(height: float) -> float:
	return clampf(height * WIDTH_PER_METRE, WIDTH_MIN, WIDTH_MAX)


static func takes_line(material: BaseMaterial3D) -> bool:
	if material == null or material.emission_enabled:
		return false
	if material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		return false
	for part in BARE:
		if material.resource_name.contains(part):
			return false
	return true


static func _height(model: Node3D) -> float:
	var top := 0.0
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var to_model := Transform3D.IDENTITY
		var at: Node = mesh
		while at != model and at is Node3D:
			to_model = (at as Node3D).transform * to_model
			at = at.get_parent()
		top = maxf(top, (to_model * mesh.get_aabb()).end.y)
	return top * model.transform.basis.get_scale().y
