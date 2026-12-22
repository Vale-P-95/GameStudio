## Puts the hand-placed objects of a land in the world: the `objects` list of the layout JSON
## (kind, position, yaw, zone, scale) read against a catalogue of kinds (size, model or
## blockout shape, collision). Objects of one kind and zone share a MultiMesh, so hundreds of
## fences or pots cost a few draw calls, and each group is culled on its own.
class_name ObjectPlacer
extends Node3D

const LAYER_WORLD := 1
## Zones wider than this are split in cells of this side, for distance culling (m).
const CELL := 200.0

var _kinds: Dictionary = {}
var _meshes: Dictionary[String, Mesh] = {}
var _shapes: Dictionary[String, Shape3D] = {}
var _placed: Dictionary[String, int] = {}


## Reads the catalogue file; an empty dictionary when it is missing or not valid JSON.
static func load_kinds(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed["kinds"] if parsed is Dictionary else {}


## Kinds used by `objects` that the catalogue does not describe (empty when all is well).
static func missing_kinds(objects: Array, kinds: Dictionary) -> PackedStringArray:
	var missing := PackedStringArray()
	for item: Dictionary in objects:
		if not kinds.has(item["k"]) and not missing.has(item["k"]):
			missing.append(item["k"])
	return missing


## Builds every object. `height_at` is a Callable(x, z) -> float.
func build(objects: Array, kinds: Dictionary, height_at: Callable) -> void:
	_kinds = kinds
	var groups: Dictionary[String, Array] = {}
	for item: Dictionary in objects:
		if not kinds.has(item["k"]):
			push_warning("ObjectPlacer: unknown kind %s" % item["k"])
			continue
		if item.has("size"):
			_add_sized(item, height_at)
			continue
		var cell := Vector2i(floori(float(item["x"]) / CELL), floori(float(item["z"]) / CELL))
		var key := "%s_%d_%d" % [item["k"], cell.x, cell.y]
		if not groups.has(key):
			groups[key] = []
		groups[key].append(item)
	for key: String in groups:
		_add_group(key, groups[key], height_at)


## How many objects of a kind were placed.
func placed(kind: String) -> int:
	return _placed.get(kind, 0)


func _transform_of(item: Dictionary, height_at: Callable) -> Transform3D:
	var x := float(item["x"])
	var z := float(item["z"])
	var turn := Basis(Vector3.UP, deg_to_rad(float(item["yaw"])))
	var at := Vector3(x, float(height_at.call(x, z)), z)
	return Transform3D(turn.scaled(Vector3.ONE * float(item.get("s", 1.0))), at)


## An object with its own size (a ploughed field): one mesh built for it alone.
func _add_sized(item: Dictionary, height_at: Callable) -> void:
	var info: Dictionary = _kinds[item["k"]]
	var instance := MeshInstance3D.new()
	instance.name = "%s_%s" % [item["k"], item["zone"]]
	instance.mesh = HollowPlainsShapes.build(String(info["shape"]), _vector(item["size"]))
	instance.transform = _transform_of(item, height_at)
	_set_visibility(instance, info)
	add_child(instance)
	_placed[item["k"]] = placed(item["k"]) + 1


func _add_group(key: String, items: Array, height_at: Callable) -> void:
	var kind := String(items[0]["k"])
	var info: Dictionary = _kinds[kind]
	if info.has("tree"):
		_add_trees(key, items, height_at)
		return
	var mesh := _mesh_of(kind)
	if mesh == null:
		push_warning("ObjectPlacer: no mesh for %s" % kind)
		return
	var origin := _transform_of(items[0], height_at).origin
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = mesh
	multi.instance_count = items.size()
	var instance := MultiMeshInstance3D.new()
	instance.name = key
	instance.position = origin
	instance.multimesh = multi
	_set_visibility(instance, info)
	add_child(instance)
	var body: StaticBody3D = null
	if info["collide"] != "none":
		body = StaticBody3D.new()
		body.name = "%s_body" % key
		body.collision_layer = LAYER_WORLD
		body.position = origin
		add_child(body)
	for i in items.size():
		var at := _transform_of(items[i], height_at)
		at.origin -= origin
		multi.set_instance_transform(i, at)
		if body != null:
			_add_collider(body, kind, at)
	_placed[kind] = placed(kind) + items.size()


## Trees keep a node each, because every tree picks its own level of detail; the renderer
## batches the ones that share a mesh. `tree` in the catalogue is a spec of TreeLibrary.
func _add_trees(key: String, items: Array, height_at: Callable) -> void:
	var kind := String(items[0]["k"])
	var info: Dictionary = _kinds[kind]
	var body := StaticBody3D.new()
	body.name = "%s_body" % key
	body.collision_layer = LAYER_WORLD
	add_child(body)
	for item: Dictionary in items:
		var at := _transform_of(item, height_at)
		var spot := Vector2i(roundi(float(item["x"]) * 10.0), roundi(float(item["z"]) * 10.0))
		add_child(TreeLibrary.build(info["tree"], at, absi(hash(spot))))
		_add_collider(body, kind, at)
	_placed[kind] = placed(kind) + items.size()


func _set_visibility(instance: GeometryInstance3D, info: Dictionary) -> void:
	instance.visibility_range_end = float(info["visible_to"])
	instance.cast_shadow = (
		GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if info["shadow"]
		else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	)


## Shapes do not take a scaled transform: the scale goes on a copy of the box, and mesh
## colliders are only used by kinds that are placed at their real size.
func _add_collider(body: StaticBody3D, kind: String, at: Transform3D) -> void:
	var info: Dictionary = _kinds[kind]
	var ratio := at.basis.get_scale().x
	var collider := CollisionShape3D.new()
	var size := _vector(info["size"]) * ratio
	if info["collide"] == "mesh" and is_equal_approx(ratio, 1.0):
		if not _shapes.has(kind):
			_shapes[kind] = _meshes[kind].create_trimesh_shape()
		collider.shape = _shapes[kind]
		collider.transform = at
	else:
		var box := BoxShape3D.new()
		box.size = size
		collider.shape = box
		var turn := at.basis.orthonormalized()
		collider.transform = Transform3D(turn, at.origin + Vector3(0.0, size.y * 0.5, 0.0))
	body.add_child(collider)


## The refined model when the catalogue names one that exists, else the blockout shape.
func _mesh_of(kind: String) -> Mesh:
	if _meshes.has(kind):
		return _meshes[kind]
	var info: Dictionary = _kinds[kind]
	var mesh := LandDressing.mesh_from_scene(String(info.get("model", "")))
	if mesh == null and String(info["shape"]) != "":
		mesh = HollowPlainsShapes.build(String(info["shape"]), _vector(info["size"]))
	if mesh == null:
		var box := BoxMesh.new()
		box.size = _vector(info["size"])
		mesh = box
	if info.has("stone"):
		mesh = mesh.duplicate() as Mesh
		mesh.surface_set_material(0, LandDressing.stone_material(info["stone"]))
	if info.has("tint"):
		var tint := Color(info["tint"]) * float(info.get("brighten", 1.0))
		mesh = LandDressing.tinted(mesh, tint)
	_meshes[kind] = mesh
	return mesh


func _vector(numbers: Array) -> Vector3:
	return Vector3(float(numbers[0]), float(numbers[1]), float(numbers[2]))
