## Gives the cloth of the Blender kit (washing on the lines) its living material: weave, woven
## patterns, light through the fabric and the shared wind. The folds are in the mesh
## (tools/blender/village_kit/linen.py); its surface carries the name CLOTH_MATERIAL.
class_name KitCloth
extends RefCounted

const CLOTH_MATERIAL := "M_HP_HouseCloth"
const CLOTH_SHADER := "res://assets/art/shaders/storybook_linen.gdshader"

static var _cloth: ShaderMaterial


## Swaps the material on every cloth surface of `target` and returns how many it found. All
## pieces share one material, so a village of washing lines costs no extra state changes.
static func dress(target: Mesh) -> int:
	var found := 0
	if target == null:
		return found
	for i in target.get_surface_count():
		var material := target.surface_get_material(i)
		if material == null or material.resource_name != CLOTH_MATERIAL:
			continue
		target.surface_set_material(i, _shared())
		found += 1
	return found


static func _shared() -> ShaderMaterial:
	if LightInCloth.is_on():
		return KitSheets.washing()
	if _cloth == null:
		_cloth = ShaderMaterial.new()
		_cloth.resource_name = CLOTH_MATERIAL
		_cloth.shader = load(CLOTH_SHADER)
	return _cloth
