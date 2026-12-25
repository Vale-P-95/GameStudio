## Writes the geometry of a level to disk for `analyze.py`: every mesh instance (MultiMesh
## instances one by one, nearest level of detail only), a height grid of the ground and the
## decks of the level. Needs a renderer: a headless one does not keep the MultiMesh places.
##
## Usage: xvfb-run -a godot --path . --rendering-driver opengl3 \
##   res://tools/godot/placement_audit/dump.tscn -- <land|room:ID> <out_dir>
extends Node

const LANDS := [
	"stillmere",
	"hollow_plains",
	"cedar_deep",
	"narrows",
	"eight_vales",
	"scrivenhold",
	"floe",
	"sentina"
]
const SETTLE_FRAMES := 30
# The terrain has a vertex every metre: a finer grid would add nothing.
const GRID_STEP := 1.0

var _meshes: Dictionary = {}  # Mesh -> index
var _mesh_info: Array = []
var _items: Array = []
var _blob := PackedByteArray()
var _root: Node


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var out := args[1]
	DirAccess.make_dir_recursive_absolute(out)
	var meta := {"land": land}
	if land.begins_with("room:"):
		var room := InteriorRoom.new()
		add_child(room)
		room.build(StringName(land.trim_prefix("room:")), InteriorRoom.load_data())
		_root = room
	else:
		_root = load(scene_of(land)).instantiate()
		for key in ["with_player", "show_poi_labels"]:
			if key in _root:
				_root.set(key, false)
		add_child(_root)
	for i in SETTLE_FRAMES:
		await get_tree().process_frame
	get_tree().paused = false
	_collect(_root)
	if _root.has_method("height_at"):
		var layout: Object = _root.get("layout")
		var size := float(layout.terrain_size())
		var side := int(size / GRID_STEP) + 1
		var heights := PackedFloat32Array()
		heights.resize(side * side)
		for j in side:
			for i in side:
				heights[j * side + i] = _root.height_at(
					-size * 0.5 + i * GRID_STEP, -size * 0.5 + j * GRID_STEP
				)
		_save(out.path_join("ground.bin"), heights.to_byte_array())
		meta["ground"] = {"size": size, "side": side, "step": GRID_STEP}
		if (
			layout.has_method("water_level")
			and layout.has_method("has_water")
			and layout.has_water()
		):
			meta["water"] = layout.water_level()
	meta["meshes"] = _mesh_info
	meta["items"] = _items
	_save(out.path_join("mesh.bin"), _blob)
	_save(out.path_join("scene.json"), JSON.stringify(meta).to_utf8_buffer())
	print("dump %s: %d instances, %d meshes" % [land, _items.size(), _mesh_info.size()])
	get_tree().quit()


static func scene_of(land: String) -> String:
	if land == "sentina":
		return "res://src/levels/sentina/sentina_graybox.tscn"
	return "res://src/levels/%s/%s_world.tscn" % [land, land]


func _save(path: String, data: PackedByteArray) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_buffer(data)


func _collect(node: Node) -> void:
	if node is MeshInstance3D or node is MultiMeshInstance3D:
		_add(node as GeometryInstance3D)
	for child in node.get_children():
		_collect(child)


func _add(node: GeometryInstance3D) -> void:
	if not node.is_visible_in_tree() or node.visibility_range_begin > 0.01:
		return
	if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		return
	var mesh: Mesh = null
	var places: Array[Transform3D] = []
	if node is MultiMeshInstance3D:
		var multi := (node as MultiMeshInstance3D).multimesh
		if multi == null or multi.mesh == null:
			return
		mesh = multi.mesh
		var shown := multi.instance_count
		if multi.visible_instance_count >= 0:
			shown = multi.visible_instance_count
		for i in shown:
			places.append(node.global_transform * multi.get_instance_transform(i))
	else:
		mesh = (node as MeshInstance3D).mesh
		places.append(node.global_transform)
	if mesh == null:
		return
	var index := _mesh_index(mesh, node)
	if index < 0:
		return
	var path := String(_root.get_path_to(node))
	var rule := String(node.get_meta(&"rule_id", ""))
	for i in places.size():
		var t := places[i]
		if not t.is_finite() or absf(t.basis.determinant()) < 1e-9:
			continue
		var b := t.basis
		var item := {
			"m": index,
			"t":
			[
				b.x.x,
				b.y.x,
				b.z.x,
				t.origin.x,
				b.x.y,
				b.y.y,
				b.z.y,
				t.origin.y,
				b.x.z,
				b.y.z,
				b.z.z,
				t.origin.z
			],
			"p": path,
		}
		if rule != "":
			item["rule"] = rule
		if node is MultiMeshInstance3D:
			item["i"] = i
		_items.append(item)


## The index of the mesh in the file, or -1 for what has no solid shape.
func _mesh_index(mesh: Mesh, node: GeometryInstance3D) -> int:
	if _meshes.has(mesh):
		return _meshes[mesh]
	var vertices := PackedVector3Array()
	var indices := PackedInt32Array()
	var materials := PackedStringArray()
	var clear := 0
	var surfaces := mesh.get_surface_count()
	for s in surfaces:
		var built := mesh as ArrayMesh
		if built != null and built.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var arrays := mesh.surface_get_arrays(s)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var base := vertices.size()
		vertices.append_array(points)
		var order: Variant = arrays[Mesh.ARRAY_INDEX]
		if order == null or (order as PackedInt32Array).is_empty():
			for i in points.size():
				indices.append(base + i)
		else:
			for i: int in order:
				indices.append(base + i)
		var material: Material = null
		if node is MeshInstance3D:
			material = (node as MeshInstance3D).get_active_material(s)
		else:
			material = node.material_override
			if material == null:
				material = mesh.surface_get_material(s)
		if material is ShaderMaterial and (material as ShaderMaterial).shader != null:
			materials.append((material as ShaderMaterial).shader.resource_path)
		elif material != null:
			materials.append(material.resource_path + "|" + material.resource_name)
			var painted := material as BaseMaterial3D
			if painted != null and painted.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
				clear += 1
	var index := -1
	if not vertices.is_empty():
		index = _mesh_info.size()
		(
			_mesh_info
			. append(
				{
					"v": [_blob.size(), vertices.size()],
					"f": [_blob.size() + vertices.size() * 12, indices.size()],
					"path": mesh.resource_path,
					"name": mesh.resource_name,
					"materials": materials,
					"clear": surfaces > 0 and clear == surfaces,
				}
			)
		)
		_blob.append_array(vertices.to_byte_array())
		_blob.append_array(indices.to_byte_array())
	_meshes[mesh] = index
	return index
