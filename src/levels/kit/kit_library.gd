## Loads the pieces of the Blender building kit once and hands out shared meshes and shapes.
## A piece lives in `<ROOT><name>/`: `<name>.glb`, `_LOD1`, `_LOD2` and `_collision`
## (assets/art/3d/environments/hollow_plains/hp_house_kit/README.md). Every mesh reads one
## atlas; the thin sepia outline goes on the solid surface of the nearest LOD only.
class_name KitLibrary
extends RefCounted

const ROOT := "res://assets/art/3d/environments/"
## Land folder of a piece, by the first word of its name; the others are of Hollow Plains.
const LANDS := {
	"forest": "cedar_deep/", "marsh": "stillmere/", "mountain": "eight_vales/", "coast": "narrows/"
}
const OUTLINE_SHADER := "res://assets/art/shaders/ink_outline.gdshader"
const SOLID_MATERIAL := "M_HP_HouseKit"
const LEAF_MATERIAL := "M_HP_HouseLeaf"
const LEAF_SHADER := "res://assets/art/shaders/kit_leaves.gdshader"
## Pieces of this land have living leaves (wind, light through them), by the word after the
## land in their name; "" is the look of the others.
const LEAF_LAND := "mountain"
const LEAF_LOOKS := {
	"": {"tall": 1.6, "sway_amplitude": 0.05},
	"bamboo": {"tall": 9.0, "sway_amplitude": 0.10, "tint": Vector3(0.62, 0.80, 0.62)},
}
const LOD_SUFFIXES: Array[String] = ["", "_LOD1", "_LOD2"]
## Thin line: metres near the camera, growth per metre and ceiling.
const OUTLINE_WIDTH := 0.004
const OUTLINE_GAIN := 0.0009
const OUTLINE_MAX := 0.022

static var _meshes: Dictionary[String, Mesh] = {}
static var _shapes: Dictionary[String, Array] = {}
static var _outline: ShaderMaterial


## Mesh of a piece at a level of detail (0 near, 2 far); the nearest existing one when the
## piece has fewer levels, null when the piece is missing.
static func mesh(piece: String, level: int, folder := "") -> Mesh:
	var key := "%s%s" % [piece, LOD_SUFFIXES[level]]
	if _meshes.has(key):
		return _meshes[key]
	var path := "%s%s.glb" % [_folder(folder if folder != "" else piece), key]
	var found := LandDressing.mesh_from_scene(path)
	if found == null and level > 0:
		found = mesh(piece, level - 1, folder)
	KitCloth.dress(found)
	if found != null and level == 0:
		_add_outline(found)
	if found != null and piece.begins_with(LEAF_LAND):
		_enliven_leaves(found, piece.get_slice("_", 1))
	_meshes[key] = found
	return found


static func _folder(piece: String) -> String:
	return "%s%s%s/" % [ROOT, LANDS.get(piece.get_slice("_", 0), "hollow_plains/"), piece]


## Collision of a piece as [Shape3D, Transform3D] pairs; empty when it has none.
static func shapes(piece: String) -> Array:
	if _shapes.has(piece):
		return _shapes[piece]
	var found := []
	var path := "%s%s_collision.glb" % [_folder(piece), piece]
	if ResourceLoader.exists(path):
		var scene := (load(path) as PackedScene).instantiate()
		for node in scene.find_children("*", "CollisionShape3D", true, false):
			var collider := node as CollisionShape3D
			var at := collider.transform
			var parent := collider.get_parent() as Node3D
			while parent != null and parent != scene:
				at = parent.transform * at
				parent = parent.get_parent() as Node3D
			found.append([collider.shape, at])
		scene.free()
	_shapes[piece] = found
	return found


## A copy of a loose piece of furniture with the shared materials of the interiors, for the
## goods and tools that stand outside the houses.
static func dressed(source: Mesh) -> Mesh:
	var copy := source.duplicate() as Mesh
	for i in copy.get_surface_count():
		var material := copy.surface_get_material(i)
		var label := material.resource_name if material != null else ""
		var pick := "interior_kit"
		if label.contains("Glow"):
			pick = "interior_glow"
		elif label.contains("Grass"):
			pick = "interior_foliage"
		copy.surface_set_material(i, load("%s/%s.tres" % [InteriorRoom.ASSET_DIR, pick]))
	return copy


static func _add_outline(target: Mesh) -> void:
	if _outline == null:
		_outline = ShaderMaterial.new()
		_outline.shader = load(OUTLINE_SHADER)
		_outline.set_shader_parameter("width", OUTLINE_WIDTH)
		_outline.set_shader_parameter("distance_gain", OUTLINE_GAIN)
		_outline.set_shader_parameter("max_width", OUTLINE_MAX)
	for i in target.get_surface_count():
		var material := target.surface_get_material(i)
		if material != null and material.resource_name == SOLID_MATERIAL:
			var inked := material.duplicate() as Material
			inked.next_pass = _outline
			target.surface_set_material(i, inked)


static func _enliven_leaves(target: Mesh, plant: String) -> void:
	for i in target.get_surface_count():
		var flat := target.surface_get_material(i) as BaseMaterial3D
		if flat == null or flat.resource_name != LEAF_MATERIAL:
			continue
		var living := ShaderMaterial.new()
		living.resource_name = LEAF_MATERIAL
		living.shader = load(LEAF_SHADER)
		living.set_shader_parameter("paint_tex", flat.albedo_texture)
		var look: Dictionary = LEAF_LOOKS.get(plant, LEAF_LOOKS[""])
		for key: String in look:
			living.set_shader_parameter(key, look[key])
		target.surface_set_material(i, living)
