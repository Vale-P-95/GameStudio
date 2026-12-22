## The trees built by tools/blender/trees/make_tree.py: bark and leaves painted by the house
## shaders, the levels of detail joined in one mesh. Trees share meshes and materials, so the
## renderer batches a wood into a few draw calls and every tree picks its own level.
class_name TreeLibrary
extends RefCounted

const DIR := "res://assets/art/3d/environments/trees/"
const LEAVES_SHADER := preload("res://assets/art/shaders/storybook_leaves.gdshader")
const BARK_SHADER := preload("res://assets/art/shaders/storybook_bark.gdshader")
const LEVELS := 3
## Distance (m) at which each level gives way to the next, for a tree at scale 1 seen by a
## 65 degree camera on a 1080 line screen. The engine scales it for other screens and sizes.
const LOD_ENDS: Array[float] = [28.0, 75.0]
## World size of a pixel one metre away, for that camera.
const PIXEL_AT_ONE_METRE := 0.00118
## Leaf atlases that wear the bark of another species.
const BARK_OF := {"shrub": "oak"}

static var _meshes: Dictionary[String, Mesh] = {}
static var _materials: Dictionary[String, ShaderMaterial] = {}


## Number of levels of detail of a model: LOD_ENDS plus the far one.
static func level_count() -> int:
	return LEVELS


## Mesh of a model ("tree_oak_a") wearing the paint of `atlas` ("oak"). The levels of detail
## live inside it, so one node or one MultiMesh is enough. Null when a file is missing.
static func mesh(model: String, atlas: String, ends: Array = LOD_ENDS) -> Mesh:
	var key := "%s|%s|%s" % [model, atlas, ends]
	if _meshes.has(key):
		return _meshes[key]
	var levels: Array[Mesh] = []
	for level in LEVELS:
		var source := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, level])
		if source == null:
			return null
		levels.append(source)
	var joined := ArrayMesh.new()
	for part: String in ["bark", "leaves"]:
		_join(joined, levels, part, ends)
		if joined.get_surface_count() > 0:
			var last := joined.get_surface_count() - 1
			if joined.surface_get_material(last) == null:
				joined.surface_set_material(last, material(part, atlas))
	_meshes[key] = joined
	return joined


## Triangles of one level of a mesh made by `mesh`; level 0 is the finest.
static func triangles(model: String, level: int) -> int:
	var source := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, level])
	return source.get_faces().size() / 3 if source != null else 0


## Adds to `joined` the surface of one part: the vertices of every level in one array, and one
## index list per level.
static func _join(joined: ArrayMesh, levels: Array[Mesh], part: String, ends: Array) -> void:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var lists: Array[PackedInt32Array] = []
	for source in levels:
		var list := PackedInt32Array()
		for i in source.get_surface_count():
			var paint := source.surface_get_material(i)
			if paint == null or paint.resource_name != part:
				continue
			var arrays := source.surface_get_arrays(i)
			for index: int in arrays[Mesh.ARRAY_INDEX]:
				list.append(index + verts.size())
			verts.append_array(arrays[Mesh.ARRAY_VERTEX])
			normals.append_array(arrays[Mesh.ARRAY_NORMAL])
			colors.append_array(arrays[Mesh.ARRAY_COLOR])
			uvs.append_array(arrays[Mesh.ARRAY_TEX_UV])
		# A part that a far level drops becomes one triangle without area.
		lists.append(list if not list.is_empty() else PackedInt32Array([0, 0, 0]))
	if verts.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = lists[0]
	var lods := {}
	for i in ends.size():
		lods[float(ends[i]) * PIXEL_AT_ONE_METRE] = lists[i + 1]
	joined.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods)


## Shared material of a part ("leaves" or "bark") of the trees that use `atlas`.
static func material(part: String, atlas: String) -> ShaderMaterial:
	if part == "bark":
		atlas = BARK_OF.get(atlas, atlas)
	var key := "%s|%s" % [part, atlas]
	if _materials.has(key):
		return _materials[key]
	var paint := ShaderMaterial.new()
	var texture := "%stextures/tree_%s_%s.png" % [DIR, atlas, part]
	paint.shader = LEAVES_SHADER if part == "leaves" else BARK_SHADER
	paint.set_shader_parameter("%s_tex" % part, load(texture))
	if part == "bark":
		var normal := "%stextures/tree_%s_bark_normal.png" % [DIR, atlas]
		paint.set_shader_parameter("bark_normal", load(normal))
	_materials[key] = paint
	return paint


## A tree ready to be added to the scene. `spec`: model (name, or a list of variants picked by
## `variant`), atlas, leaf_tint (colour, optional), scale (optional), visible_to (m).
static func build(spec: Dictionary, at: Transform3D, variant: int = 0) -> MeshInstance3D:
	var tree := MeshInstance3D.new()
	tree.transform = at.scaled_local(Vector3.ONE * float(spec.get("scale", 1.0)))
	var models: Array = spec["model"] if spec["model"] is Array else [spec["model"]]
	var model := String(models[variant % models.size()])
	tree.mesh = mesh(model, String(spec["atlas"]))
	if tree.mesh == null:
		push_warning("TreeLibrary: %s is not complete" % model)
	tree.visibility_range_end = float(spec.get("visible_to", 900.0))
	tree.set_instance_shader_parameter("leaf_tint", _tint_of(spec, variant))
	return tree


## Colour of one tree: the tint of the kind with a small change of its own.
static func _tint_of(spec: Dictionary, variant: int) -> Color:
	var tint := Color(spec.get("leaf_tint", "#FFFFFF"))
	var shift := float(hash(variant) % 100) / 100.0 - 0.5
	return Color(tint.r * (1.0 + shift * 0.16), tint.g * (1.0 + shift * 0.05), tint.b)
