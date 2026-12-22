## The trees built by tools/blender/trees/make_tree.py: one mesh per level of detail, bark and
## leaves painted by the house shaders. A tree is a small group of MeshInstance3D that share
## meshes and materials, so the renderer batches a wood into a few draw calls and every tree
## still picks its own level of detail.
class_name TreeLibrary
extends RefCounted

const DIR := "res://assets/art/3d/environments/trees/"
const LEAVES_SHADER := preload("res://assets/art/shaders/storybook_leaves.gdshader")
const BARK_SHADER := preload("res://assets/art/shaders/storybook_bark.gdshader")
## Distance (m) at which each level gives way to the next, for a tree at scale 1.
const LOD_ENDS: Array[float] = [28.0, 75.0]
## Overlap of two levels (m): the switch does not flicker when the camera stands on the line.
const LOD_MARGIN := 2.0
## Leaf atlases that wear the bark of another species.
const BARK_OF := {"shrub": "oak"}

static var _meshes: Dictionary[String, Mesh] = {}
static var _materials: Dictionary[String, ShaderMaterial] = {}


## Number of levels of detail of a model: LOD_ENDS plus the far one.
static func level_count() -> int:
	return LOD_ENDS.size() + 1


## Mesh of a model ("tree_oak_a") at a level, wearing the paint of `atlas` ("oak"). Null when
## the file is missing.
static func mesh(model: String, level: int, atlas: String) -> Mesh:
	var key := "%s|%d|%s" % [model, level, atlas]
	if _meshes.has(key):
		return _meshes[key]
	var source := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, level])
	if source == null:
		return null
	var painted := source.duplicate() as Mesh
	for i in painted.get_surface_count():
		var paint := painted.surface_get_material(i)
		var leafy := paint != null and paint.resource_name == "leaves"
		painted.surface_set_material(i, material("leaves" if leafy else "bark", atlas))
	_meshes[key] = painted
	return painted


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
static func build(spec: Dictionary, at: Transform3D, variant: int = 0) -> Node3D:
	var root := Node3D.new()
	root.transform = at.scaled_local(Vector3.ONE * float(spec.get("scale", 1.0)))
	var models: Array = spec["model"] if spec["model"] is Array else [spec["model"]]
	var model := String(models[variant % models.size()])
	var reach := root.transform.basis.get_scale().x
	var from := 0.0
	for level in level_count():
		var shape := mesh(model, level, String(spec["atlas"]))
		if shape == null:
			push_warning("TreeLibrary: %s has no LOD%d" % [model, level])
			continue
		var last := level == LOD_ENDS.size()
		var to := float(spec.get("visible_to", 900.0)) if last else LOD_ENDS[level] * reach
		var part := MeshInstance3D.new()
		part.name = "LOD%d" % level
		part.mesh = shape
		part.visibility_range_begin = from
		part.visibility_range_begin_margin = LOD_MARGIN if level > 0 else 0.0
		part.visibility_range_end = to
		part.visibility_range_end_margin = LOD_MARGIN
		part.set_instance_shader_parameter("leaf_tint", _tint_of(spec, variant))
		root.add_child(part)
		from = to
	return root


## Colour of one tree: the tint of the kind with a small change of its own.
static func _tint_of(spec: Dictionary, variant: int) -> Color:
	var tint := Color(spec.get("leaf_tint", "#FFFFFF"))
	var shift := float(hash(variant) % 100) / 100.0 - 0.5
	return Color(tint.r * (1.0 + shift * 0.16), tint.g * (1.0 + shift * 0.05), tint.b)
