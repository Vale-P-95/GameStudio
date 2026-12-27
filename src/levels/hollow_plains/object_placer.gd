## Puts the hand-placed objects of a land in the world: the `objects` list of the layout JSON
## (kind, position, yaw, zone, scale) read against a catalogue of kinds (size, model or
## blockout shape, collision). Objects of one kind and zone share a MultiMesh, so hundreds of
## fences or pots cost a few draw calls, and each group is culled on its own.
class_name ObjectPlacer
extends Node3D

const LAYER_WORLD := 1
## Zones wider than this are split in cells of this side, for distance culling (m).
const CELL := 200.0
## A kind seen only from near goes in cells no wider than this share of its distance: measured
## from the middle of a wide cell, a chair showed up when Wren was already beside it.
const CELL_SHARE := 0.4
const SMALLEST_CELL := 20.0
## No piece of a group changes level nearer than this many times its radius, or than the distance
## of its catalogue entry when that is shorter.
const NEAREST_CHANGE := 6.0
## Shortest stretch given to the middle level (m).
const SHORTEST_LEVEL := 8.0
## Small pieces of the building kit (walls, fences) are grouped in cells of this side (m), so
## each cell can pass to the next level of detail on its own, at these distances. A kind that is
## heavy or stands in thick groups (bamboo, maples) has its own `cell` and `lod` in the catalogue.
const KIT_CELL := 30.0
const KIT_STEPS: Array[float] = [22.0, 55.0]
## Level of detail that casts the shadows of the kit pieces.
const SHADOW_LEVEL := 2
## From MERGE_FROM metres on, kinds with their own small `cell` are drawn by cells this wide (m).
const MERGE_FROM := 60.0
const MERGE_CELL := 40.0
## The sepia line of the kit has no width beyond this distance (land_line.gdshader, fade_out), so
## a level that only shows further off need not be drawn a second time for it.
const INK_GONE := 30.0
## A kind without `far_shadow` keeps its shadow for this many times its largest side: at the end
## of the near level it was still wide on the screen, and it went in one frame.
const SHADOW_SIZES := 8.0

var _kinds: Dictionary = {}
var _meshes: Dictionary[String, Mesh] = {}
var _shapes: Dictionary[String, Shape3D] = {}
var _placed: Dictionary[String, int] = {}
var _far: Dictionary[String, Dictionary] = {}
var _shadow_meshes: Dictionary[String, Mesh] = {}
var _bare_meshes: Dictionary[Mesh, Mesh] = {}
var _bare_materials: Dictionary[Material, Material] = {}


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
		var info: Dictionary = kinds[item["k"]]
		if info.get("building", false):
			_add_building(item, height_at)
			continue
		var side := _cell_of(info)
		var cell := Vector2i(floori(float(item["x"]) / side), floori(float(item["z"]) / side))
		var key := "%s_%d_%d" % [item["k"], cell.x, cell.y]
		if not groups.has(key):
			groups[key] = []
		groups[key].append(item)
	for key: String in groups:
		_add_group(key, groups[key], height_at)
	_add_far_cells()


## Side of the cells that group the objects of a kind (m).
static func _cell_of(info: Dictionary) -> float:
	if info.has("cell") or info.has("kit"):
		return float(info.get("cell", KIT_CELL))
	return clampf(float(info["visible_to"]) * CELL_SHARE, SMALLEST_CELL, CELL)


## How many objects of a kind were placed.
func placed(kind: String) -> int:
	return _placed.get(kind, 0)


## An object stands on the ground, or at its own `y` (retaining walls), `up` metres higher. A
## `pitch` (degrees) raises its +X end: a handrail follows the slope of its path.
func _transform_of(item: Dictionary, height_at: Callable) -> Transform3D:
	var x := float(item["x"])
	var z := float(item["z"])
	var turn := Basis(Vector3.UP, deg_to_rad(float(item["yaw"])))
	if item.has("pitch"):
		turn *= Basis(Vector3.BACK, deg_to_rad(float(item["pitch"])))
	var ground := float(item["y"]) if item.has("y") else float(height_at.call(x, z))
	var at := Vector3(x, ground + float(item.get("up", 0.0)), z)
	var size := float(item.get("s", 1.0))
	# `sy` stretches the height alone: a rope ladder cut to the drop it hangs over.
	var stretch := Vector3(size, size * float(item.get("sy", 1.0)), size)
	return Transform3D(turn.scaled_local(stretch), at)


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


## Every building placed; each keeps the door entries of its catalogue kind in meta "doors".
func buildings() -> Array[KitBuilding]:
	var found: Array[KitBuilding] = []
	for child in get_children():
		if child is KitBuilding:
			found.append(child)
	return found


## A building of the kit: a node of its own, with its levels of detail, doors and sails. `ways`
## in the catalogue are ways in without a leaf of their own: gates and hatches with two leaves.
func _add_building(item: Dictionary, height_at: Callable) -> void:
	var kind := String(item["k"])
	var building := KitBuilding.new()
	building.name = "%s_%d" % [kind, placed(kind)]
	building.transform = _transform_of(item, height_at)
	building.setup(_kinds[kind], item, LAYER_WORLD)
	var doors: Array = _kinds[kind].get("doors", [])
	building.set_meta(&"doors", doors + (_kinds[kind].get("ways", []) as Array))
	add_child(building)
	_placed[kind] = placed(kind) + 1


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
	instance.set_meta("rule_id", kind)
	instance.position = origin
	instance.multimesh = multi
	_set_visibility(instance, info)
	add_child(instance)
	var body: StaticBody3D = null
	if info["collide"] != "none":
		body = StaticBody3D.new()
		body.name = "%s_body" % key
		body.set_meta(&"floor", kind)
		body.collision_layer = LAYER_WORLD
		body.position = origin
		add_child(body)
	var spots: Array[Transform3D] = []
	for i in items.size():
		var at := _transform_of(items[i], height_at)
		at.origin -= origin
		multi.set_instance_transform(i, at)
		spots.append(at)
		if body != null:
			_add_collider(body, kind, at)
		if KitExtras.data().has(info.get("kit", "")):
			_add_extras(instance, String(info["kit"]), at)
	if info.has("kit"):
		# A layout object can end its group's shadow sooner (the small dressing of a far ledge).
		if items[0].has("shadow_to"):
			info = info.duplicate()
			info["shadow_to"] = items[0]["shadow_to"]
		_add_kit_levels(instance, spots, info)
	_placed[kind] = placed(kind) + items.size()


## What the collision of a grouped kit piece leaves out: its ladders and rails, see KitExtras.
func _add_extras(host: Node3D, kit: String, at: Transform3D) -> void:
	var body := StaticBody3D.new()
	body.name = "%s_extras" % kit
	body.set_meta(&"floor", kit)
	body.collision_layer = LAYER_WORLD
	body.transform = at.orthonormalized()
	host.add_child(body, true)
	KitExtras.add(body, kit, at.basis.get_scale())


## Farther levels of detail of a group of small kit pieces, at the same `spots`. The catalogue
## can name closer distances for a heavy piece (`steps`) and drop the shadow of its far levels
## (`far_shadow` false).
func _add_kit_levels(
	near: MultiMeshInstance3D, spots: Array[Transform3D], info: Dictionary
) -> void:
	var gradual := is_gradual(info)
	var steps := _steps_of(info) if gradual else steps_for(info, spots, near.multimesh.mesh)
	var parts: Array = [near]
	near.visibility_range_end = float(steps[0])
	for level: int in [1, 2]:
		var far := _kit_group(near, spots, info, level)
		far.visibility_range_begin = float(steps[level - 1])
		if info.get("lean", false):
			_drop_hidden_ink(far, spots)
		far.visibility_range_end = float(steps[1] if level == 1 else info["visible_to"])
		if level == 2 and _is_merged(info):
			far.visibility_range_end = MERGE_FROM + MERGE_CELL
			_keep_far(far, spots, info)
		add_child(far)
		parts.append(far)
	LodBounds.share(self, parts)
	if gradual:
		_let_levels_overlap(parts, steps, spots)
	near.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if info["shadow"]:
		_add_kit_shadow(near, spots, info, float(steps[0]))


## The distances where a group changes level, from its middle: far enough that no piece changes
## under the eyes of Wren. The nearest one of a wide group used to change a few steps away.
static func steps_for(info: Dictionary, spots: Array[Transform3D], mesh: Mesh) -> Array:
	var steps := _steps_of(info)
	var piece := 0.0
	for spot in spots:
		piece = maxf(piece, spot.basis.get_scale().x)
	piece *= mesh.get_aabb().size.length() * 0.5 if mesh != null else 0.0
	var first := float(steps[0])
	first = maxf(first, minf(first, piece * NEAREST_CHANGE) + LodBounds.spread(spots))
	return [first, maxf(float(steps[1]), first + SHORTEST_LEVEL)]


static func _steps_of(info: Dictionary) -> Array:
	return info.get("steps", info.get("lod", KIT_STEPS))


## The plants of the kit pass from one level to the next stem by stem (GradualLevels).
static func is_gradual(info: Dictionary) -> bool:
	var piece := String(info.get("kit", ""))
	return GradualLevels.is_plant(piece) and GradualLevels.can_change(KitLibrary.mesh(piece, 0))


## Each plant changes at its own distance, while a node is shown by the distance of the middle of
## its box: the nodes of two levels stay on together for as long as any of their plants changes,
## and no longer, because in that stretch both are drawn.
func _let_levels_overlap(parts: Array, steps: Array, spots: Array[Transform3D]) -> void:
	var near := parts[0] as MultiMeshInstance3D
	var piece := near.multimesh.mesh.get_aabb()
	var box := spots[0] * piece
	for spot in spots:
		box = box.merge(spot * piece)
	var radius := 0.0
	for spot in spots:
		radius = maxf(radius, spot.origin.distance_to(box.get_center()))
	for i in 2:
		var before := parts[i] as MultiMeshInstance3D
		var after := parts[i + 1] as MultiMeshInstance3D
		before.visibility_range_end = float(steps[i]) * GradualLevels.LATER + radius
		after.visibility_range_begin = maxf(float(steps[i]) * GradualLevels.FROM - radius, 0.0)
		# They end by giving way to the next level, not by vanishing.
		before.set_meta(DrawDistance.DONE, true)


func _kit_group(
	near: MultiMeshInstance3D, spots: Array[Transform3D], info: Dictionary, level: int
) -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = _kit_mesh(info, level)
	multi.instance_count = spots.size()
	for i in spots.size():
		multi.set_instance_transform(i, spots[i])
	var group := MultiMeshInstance3D.new()
	group.name = "%s_LOD%d" % [near.name, level]
	group.position = near.position
	group.multimesh = multi
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return group


## The shadow of the whole group comes from the lightest mesh, as for the buildings: the full
## models would be drawn again in every cascade of the sun.
func _add_kit_shadow(
	near: MultiMeshInstance3D, spots: Array[Transform3D], info: Dictionary, near_end: float
) -> void:
	var shade := _kit_group(near, spots, info, SHADOW_LEVEL)
	shade.name = "%s_shadow" % near.name
	if is_gradual(info):
		# One level at every distance: nothing changes over.
		shade.multimesh.mesh = KitLibrary.mesh(String(info["kit"]), SHADOW_LEVEL)
	if info.get("lean", false):
		shade.multimesh.mesh = _one_surface(String(info["kit"]), shade.multimesh.mesh)
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	shade.visibility_range_end = (
		float(info["visible_to"])
		if info.get("far_shadow", true)
		else shadow_end(info, spots, near_end)
	)
	if _is_merged(info):
		shade.visibility_range_end = minf(shade.visibility_range_end, MERGE_FROM + MERGE_CELL)
	shade.visibility_range_end = minf(shade.visibility_range_end, float(info.get("shadow_to", INF)))
	add_child(shade)


## Where the shadow of a kind without `far_shadow` ends (m).
static func shadow_end(info: Dictionary, spots: Array[Transform3D], near_end: float) -> float:
	var side := 0.0
	for metres: float in info.get("size", [0.0]):
		side = maxf(side, metres)
	var largest := 1.0
	for spot in spots:
		largest = maxf(largest, spot.basis.get_scale().x)
	return clampf(
		side * largest * SHADOW_SIZES + LodBounds.spread(spots),
		near_end,
		maxf(float(info["visible_to"]), near_end)
	)


## Takes the ink off a far level when every piece of it is out of the reach of the line.
func _drop_hidden_ink(far: MultiMeshInstance3D, spots: Array[Transform3D]) -> void:
	var mesh := far.multimesh.mesh
	if mesh == null:
		return
	var box := mesh.get_aabb()
	var reach := maxf(box.position.length(), box.end.length())
	var spread := 0.0
	for at in spots:
		spread = maxf(spread, at.origin.length() + reach * at.basis.get_scale().x)
	if far.visibility_range_begin - spread >= INK_GONE:
		far.multimesh.mesh = _bare(mesh)


## A copy of `mesh` whose materials draw no sepia line.
func _bare(mesh: Mesh) -> Mesh:
	if _bare_meshes.has(mesh):
		return _bare_meshes[mesh]
	var bare := mesh.duplicate() as Mesh
	var changed := false
	for surface in bare.get_surface_count():
		var material := bare.surface_get_material(surface)
		if material == null or not material.next_pass is ShaderMaterial:
			continue
		var line := material.next_pass as ShaderMaterial
		if line.shader == null:
			continue
		# The line of a plant is a variant without a file of its own (GradualLevels).
		var of_plant := line.shader.code.begins_with(GradualLevels.DEFINE)
		if not of_plant and line.shader.resource_path != LandDressing.OUTLINE_SHADER:
			continue
		if not _bare_materials.has(material):
			var copy := material.duplicate() as Material
			copy.next_pass = null
			_bare_materials[material] = copy
		bare.surface_set_material(surface, _bare_materials[material])
		changed = true
	_bare_meshes[mesh] = bare if changed else mesh
	return _bare_meshes[mesh]


## The same triangles as `mesh` in a single surface, for a mesh that only casts shadows: a
## piece with several materials is otherwise drawn once per material in every cascade of the sun.
## A mesh with see-through or two-sided surfaces is left as it is.
func _one_surface(kit: String, mesh: Mesh) -> Mesh:
	if _shadow_meshes.has(kit):
		return _shadow_meshes[kit]
	_shadow_meshes[kit] = mesh
	if mesh == null or mesh.get_surface_count() < 2:
		return mesh
	var tool := SurfaceTool.new()
	for surface in mesh.get_surface_count():
		var plain := mesh.surface_get_material(surface) as BaseMaterial3D
		if plain != null and not _is_solid(plain):
			return mesh
		tool.append_from(mesh, surface, Transform3D.IDENTITY)
	_shadow_meshes[kit] = tool.commit()
	return _shadow_meshes[kit]


func _is_solid(material: BaseMaterial3D) -> bool:
	return (
		material.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
		and material.cull_mode == BaseMaterial3D.CULL_BACK
	)


## True for a kind that wide cells draw from far away.
func _is_merged(info: Dictionary) -> bool:
	return info.has("cell") and float(info["visible_to"]) > MERGE_FROM


## Puts the pieces of a small cell in the wide cell that draws them from far away.
func _keep_far(small: MultiMeshInstance3D, spots: Array[Transform3D], info: Dictionary) -> void:
	var origin := small.position
	var cell := Vector2i(floori(origin.x / MERGE_CELL), floori(origin.z / MERGE_CELL))
	var key := "%s_far_%d_%d" % [info["kit"], cell.x, cell.y]
	if not _far.has(key):
		_far[key] = {"info": info, "spots": [] as Array[Transform3D], "small": []}
	_far[key]["small"].append(small)
	for at in spots:
		_far[key]["spots"].append(Transform3D(at.basis, at.origin + origin))


## Kinds with small cells (bamboo, irises) would cost a draw call for every cell in sight: from
## MERGE_FROM on, a wide cell draws them with the same mesh and hides them in the same frame
## (visibility_parent), so nothing shows and no plant is drawn twice.
func _add_far_cells() -> void:
	for key: String in _far:
		var info: Dictionary = _far[key]["info"]
		var spots: Array[Transform3D] = _far[key]["spots"]
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.mesh = _kit_mesh(info, 2)
		multi.instance_count = spots.size()
		var origin := spots[0].origin
		for i in spots.size():
			multi.set_instance_transform(i, Transform3D(spots[i].basis, spots[i].origin - origin))
		var wide := MultiMeshInstance3D.new()
		wide.name = key
		wide.position = origin
		wide.multimesh = multi
		_set_visibility(wide, info)
		wide.visibility_range_begin = MERGE_FROM
		wide.set_meta(DrawDistance.WIDE_CELL, true)
		if not info.get("far_shadow", true):
			wide.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(wide)
		for small: MultiMeshInstance3D in _far[key]["small"]:
			small.visibility_parent = small.get_path_to(wide)
	_far.clear()


## Trees keep a node each, because every tree picks its own level of detail; the renderer
## batches the ones that share a mesh. `tree` in the catalogue is a spec of TreeLibrary.
func _add_trees(key: String, items: Array, height_at: Callable) -> void:
	var kind := String(items[0]["k"])
	var info: Dictionary = _kinds[kind]
	var solid := String(info["collide"]) != "none"
	var body := StaticBody3D.new()
	body.name = "%s_body" % key
	body.collision_layer = LAYER_WORLD
	add_child(body)
	for item: Dictionary in items:
		var at := _transform_of(item, height_at)
		var spot := Vector2i(roundi(float(item["x"]) * 10.0), roundi(float(item["z"]) * 10.0))
		add_child(TreeLibrary.build(info["tree"], at, absi(hash(spot))))
		if solid:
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
	if info["collide"] == "kit":
		for pair: Array in KitLibrary.shapes(String(info["kit"]), at.basis.get_scale().x):
			var part := CollisionShape3D.new()
			part.shape = pair[0]
			part.transform = at.orthonormalized() * (pair[1] as Transform3D)
			body.add_child(part)
		return
	var ratio := at.basis.get_scale().x
	var collider := CollisionShape3D.new()
	var size := _vector(info["size"]) * ratio
	if info["collide"] == "mesh" and is_equal_approx(ratio, 1.0):
		if not _shapes.has(kind):
			_shapes[kind] = _meshes[kind].create_trimesh_shape()
		collider.shape = _shapes[kind]
		collider.transform = at
	elif info["collide"] == "trunk":
		var trunk := CylinderShape3D.new()
		var grown := at.basis.get_scale().y
		trunk.radius = size.x * 0.5 * grown
		trunk.height = size.y
		collider.shape = trunk
		collider.position = at.origin + Vector3(0.0, size.y * 0.5 - 1.0, 0.0)
	else:
		var box := BoxShape3D.new()
		box.size = size
		collider.shape = box
		var turn := at.basis.orthonormalized()
		collider.transform = Transform3D(turn, at.origin + Vector3(0.0, size.y * 0.5, 0.0))
	body.add_child(collider)


## One level of a kit piece, with the tint the catalogue asks for (the wheat is turned golden).
func _kit_mesh(info: Dictionary, level: int) -> Mesh:
	var piece := String(info["kit"])
	var tint := Color(info.get("tint", "#FFFFFF")) * float(info.get("brighten", 1.0))
	if is_gradual(info):
		var rebuild: Array = info.get("rebuild", [])
		return GradualLevels.kit_mesh(piece, level, _steps_of(info), tint, rebuild)
	var mesh := KitLibrary.mesh(piece, level)
	return LandDressing.tinted(mesh, tint) if info.has("tint") else mesh


## The refined model when the catalogue names one that exists, else the blockout shape.
func _mesh_of(kind: String) -> Mesh:
	if _meshes.has(kind):
		return _meshes[kind]
	var info: Dictionary = _kinds[kind]
	if info.has("kit"):
		_meshes[kind] = _kit_mesh(info, 0)
		return _meshes[kind]
	var mesh := LandDressing.mesh_from_scene(String(info.get("model", "")))
	if info.has("far_model"):
		var far := LandDressing.mesh_from_scene(String(info["far_model"]))
		mesh = LodMesh.with_far(mesh, far, float(info["far_from"]))
	if mesh != null and info.get("dressed", false):
		mesh = KitLibrary.dressed(mesh)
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
