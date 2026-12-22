## Loads the pieces of the Blender building kit once and hands out shared meshes and shapes.
## A piece lives in `<ROOT><name>/`: `<name>.glb`, `_LOD1`, `_LOD2` and `_collision`
## (assets/art/3d/environments/hollow_plains/hp_house_kit/README.md). Every mesh reads one
## atlas; the thin sepia outline goes on the solid surface of the nearest LOD only.
class_name KitLibrary
extends RefCounted

const ROOT := "res://assets/art/3d/environments/hollow_plains/"
const OUTLINE_SHADER := "res://assets/art/shaders/ink_outline.gdshader"
const SOLID_MATERIAL := "M_HP_HouseKit"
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
	var path := "%s%s/%s.glb" % [ROOT, folder if folder != "" else piece, key]
	var found := LandDressing.mesh_from_scene(path)
	if found == null and level > 0:
		found = mesh(piece, level - 1, folder)
	KitCloth.dress(found)
	if found != null and level == 0:
		_add_outline(found)
	_meshes[key] = found
	return found


## Collision of a piece as [Shape3D, Transform3D] pairs; empty when it has none.
static func shapes(piece: String) -> Array:
	if _shapes.has(piece):
		return _shapes[piece]
	var found := []
	var path := "%s%s/%s_collision.glb" % [ROOT, piece, piece]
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
