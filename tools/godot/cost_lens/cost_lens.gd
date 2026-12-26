## Finds what a view pays for and does not show. For every thing the engine would draw from a
## camera it counts draw calls and triangles as the engine does, then looks at each instance on
## its own: which ones stand outside the frame, which ones hide behind something, and which ones
## are drawn with a finer model than their own distance asks, because their cell has one level
## for all.
##
## The engine's own counter cannot tell: for a MultiMesh whose mesh has levels of detail it
## counts the triangles of one instance (render_forward_clustered.cpp, 4.7.2, line 1112).
##
## Observations only, no verdicts. Run it with cost_lens_run.tscn.
extends RefCounted

const DepthMap := preload("res://tools/godot/cost_lens/depth_map.gd")

## Triangles of one level of a surface: distance threshold data and count.
const LEVEL_EDGE := 0
const LEVEL_TRIANGLES := 1

## Distance factor of the engine: how far one metre covers one pixel, for this camera and width.
var pixel_reach := 1.0

var _eye := Vector3.ZERO
var _planes: Array[Plane] = []
var _view := Transform3D.IDENTITY
var _projection := Projection()
var _depth: DepthMap
var _levels: Dictionary[RID, Array] = {}
var _cascades: Array[Rect2] = []
## The true outline of each slice, seen from the sun.
var _outlines: Array[PackedVector3Array] = []
var _sun := Basis.IDENTITY


## `width` is the screen the count is for (pixels): it moves the levels of detail. `depth` may
## be null: nothing then counts as hidden.
func aim(camera: Camera3D, width: int, depth: DepthMap = null) -> void:
	_eye = camera.global_position
	_view = camera.get_camera_transform().affine_inverse()
	_projection = camera.get_camera_projection()
	_planes.assign(camera.get_frustum())
	_depth = depth
	pixel_reach = width * _projection.x.x * 0.5


## The four slices of the sun's shadow, as rectangles seen from the sun.
func light(sun: DirectionalLight3D, camera: Camera3D) -> void:
	_cascades.clear()
	_outlines.clear()
	if sun == null or not sun.shadow_enabled:
		return
	_sun = sun.global_basis.orthonormalized().inverse()
	var reach := minf(sun.directional_shadow_max_distance, camera.far)
	var ends: Array[float] = [
		0.0,
		sun.directional_shadow_split_1,
		sun.directional_shadow_split_2,
		sun.directional_shadow_split_3,
		1.0
	]
	var unproject := _projection.inverse()
	for i in 4:
		var box := Rect2()
		var first := true
		var corners := PackedVector2Array()
		for edge: float in [ends[i], ends[i + 1]]:
			var deep := maxf(edge * reach, camera.near)
			for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
				var ray := unproject * Vector4(corner.x, corner.y, 1.0, 1.0)
				var point := Vector3(ray.x, ray.y, ray.z) / ray.w
				point *= deep / -point.z
				var flat := _sun * (_view.affine_inverse() * point)
				corners.append(Vector2(flat.x, flat.y))
				if first:
					box = Rect2(flat.x, flat.y, 0.0, 0.0)
					first = false
				box = box.expand(Vector2(flat.x, flat.y))
		_cascades.append(box)
		_outlines.append(_sides(corners))


## One row for each thing drawn under `root`, heaviest first. Keys: `label`, `path`, `draws`,
## `instances`, `triangles`, `outside`, `hidden`, `finer` (triangles), `shadow_draws`,
## `shadow_triangles`, `shadow_idle` (instances whose shadow no slice of the view can catch),
## `shadow_split` (the same slice by slice) and `shadow_finer`.
func survey(root: Node) -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for node in root.find_children("*", "GeometryInstance3D", true, false):
		var row := _look_at(node as GeometryInstance3D)
		if not row.is_empty():
			rows.append(row)
	rows.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.triangles > b.triangles)
	return rows


## Adds up the rows that share a label.
static func by_label(rows: Array[Dictionary]) -> Array[Dictionary]:
	var sums: Dictionary[String, Dictionary] = {}
	for row in rows:
		if not sums.has(row.label):
			sums[row.label] = {"label": row.label, "nodes": 0}
		var sum := sums[row.label]
		sum.nodes += 1
		for key: String in row:
			if row[key] is int:
				sum[key] = int(sum.get(key, 0)) + int(row[key])
	var list: Array[Dictionary] = []
	list.assign(sums.values())
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.triangles > b.triangles)
	return list


## The distance rule of the engine: the level of a surface for something `size` times its model.
static func level_at(levels: Array, size: float, away: float, reach: float) -> int:
	var chosen := 0
	for i in range(1, levels.size()):
		if float(levels[i][LEVEL_EDGE]) * size * reach > away:
			break
		chosen = i
	return chosen


func _look_at(node: GeometryInstance3D) -> Dictionary:
	var many := node as MultiMeshInstance3D
	var mesh := _mesh_of(node)
	if mesh == null or not node.is_visible_in_tree():
		return {}
	var count := _count_of(many)
	var box := node.custom_aabb if node.custom_aabb.has_volume() else node.get_aabb()
	var world := node.global_transform * box
	if count == 0 or not _in_range(node, world):
		return {}
	var shades := node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var on_screen := not shades and _in_frame(world)
	var slices := 0
	if node.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		slices = _slices(world)
	if not on_screen and slices == 0:
		return {}
	var gap := world.position.max(_eye).min(world.end).distance_to(_eye)
	var size := node.global_basis.get_scale()
	var scale := maxf(size.x, maxf(size.y, size.z)) * node.lod_bias
	var surfaces := _surfaces(mesh)
	var passes := _passes(node, mesh)
	var one := 0
	var draws := 0
	for i in surfaces.size():
		var level := level_at(surfaces[i], scale, gap, pixel_reach)
		one += int(surfaces[i][level][LEVEL_TRIANGLES]) * passes[i]
		draws += passes[i]
	var row := {
		"label": _label(node),
		"path": String(node.get_path()),
		"draws": draws if on_screen else 0,
		"instances": count if on_screen else 0,
		"triangles": one * count if on_screen else 0,
		"outside": 0,
		"hidden": 0,
		"finer": 0,
		"shadow_draws": draws * slices,
		"shadow_triangles": one * count * slices,
		"shadow_idle": 0,
		"shadow_split": 0,
		"shadow_finer": 0,
	}
	if slices > 0 and many != null:
		_look_at_shadows(row, node, many, mesh, surfaces, passes, one, slices)
	if on_screen:
		_look_closer(row, node, many, mesh, box, surfaces, passes, one, count)
	return row


func _mesh_of(node: GeometryInstance3D) -> Mesh:
	if node is MeshInstance3D:
		return (node as MeshInstance3D).mesh
	var many := (node as MultiMeshInstance3D).multimesh if node is MultiMeshInstance3D else null
	return many.mesh if many != null else null


func _count_of(many: MultiMeshInstance3D) -> int:
	if many == null:
		return 1
	var shown := many.multimesh.visible_instance_count
	return shown if shown >= 0 else many.multimesh.instance_count


func _in_range(node: GeometryInstance3D, world: AABB) -> bool:
	var middle := world.get_center().distance_to(_eye)
	if middle < node.visibility_range_begin:
		return false
	if node.visibility_range_end > 0.0 and middle >= node.visibility_range_end:
		return false
	return not _taken_over(node)


## Instance by instance: outside the frame, hidden, or finer than its own distance asks.
func _look_closer(
	row: Dictionary,
	node: GeometryInstance3D,
	many: MultiMeshInstance3D,
	mesh: Mesh,
	box: AABB,
	surfaces: Array,
	passes: PackedInt32Array,
	one: int,
	count: int
) -> void:
	if many == null:
		if _depth != null and _depth.hides(node.global_transform * box, _view, _projection):
			row.hidden = one
		return
	var model := mesh.get_aabb()
	for at in _places(node, many, count):
		var here := at * model
		if not _in_frame(here):
			row.outside += one
			continue
		if _depth != null and _depth.hides(here, _view, _projection):
			row.hidden += one
			continue
		var enough := _enough(node, at, here, surfaces, passes)
		row.finer += maxi(one - enough, 0)


## The same for the shadows: which instances throw one that some slice of the view can catch.
func _look_at_shadows(
	row: Dictionary,
	node: GeometryInstance3D,
	many: MultiMeshInstance3D,
	mesh: Mesh,
	surfaces: Array,
	passes: PackedInt32Array,
	one: int,
	slices: int
) -> void:
	var model := mesh.get_aabb()
	for at in _places(node, many, _count_of(many)):
		var here := at * model
		var caught := _caught(here)
		if caught == 0:
			row.shadow_idle += one * slices
			continue
		row.shadow_split += one * maxi(slices - caught, 0)
		row.shadow_finer += maxi(one - _enough(node, at, here, surfaces, passes), 0) * slices


## The transforms of the instances in the world.
func _places(node: Node3D, many: MultiMeshInstance3D, count: int) -> Array[Transform3D]:
	var data := many.multimesh.buffer
	var stride := data.size() / maxi(many.multimesh.instance_count, 1)
	var found: Array[Transform3D] = []
	for i in count:
		var k := i * stride
		var own := Transform3D(
			Vector3(data[k], data[k + 4], data[k + 8]),
			Vector3(data[k + 1], data[k + 5], data[k + 9]),
			Vector3(data[k + 2], data[k + 6], data[k + 10]),
			Vector3(data[k + 3], data[k + 7], data[k + 11])
		)
		found.append(node.global_transform * own)
	return found


## Triangles of one instance at the level its own distance asks for.
func _enough(
	node: GeometryInstance3D, at: Transform3D, here: AABB, surfaces: Array, passes: PackedInt32Array
) -> int:
	var gap := here.position.max(_eye).min(here.end).distance_to(_eye)
	var scale := at.basis.y.length() * node.lod_bias
	var enough := 0
	for s in surfaces.size():
		var level := level_at(surfaces[s], scale, gap, pixel_reach)
		enough += int(surfaces[s][level][LEVEL_TRIANGLES]) * passes[s]
	return enough


## [distance data, triangles] of every level of every surface, finest first.
func _surfaces(mesh: Mesh) -> Array:
	var rid := mesh.get_rid()
	if _levels.has(rid):
		return _levels[rid]
	var found := []
	for i in mesh.get_surface_count():
		var surface := RenderingServer.mesh_get_surface(rid, i)
		var drawn := int(surface.get("index_count", 0))
		if drawn == 0:
			drawn = int(surface.get("vertex_count", 0))
		var small := int(surface.get("vertex_count", 0)) <= 65536
		var levels := [[0.0, drawn / 3]]
		for level: Dictionary in surface.get("lods", []):
			var bytes := (level["index_data"] as PackedByteArray).size()
			levels.append([float(level["edge_length"]), bytes / (2 if small else 4) / 3])
		found.append(levels)
	_levels[rid] = found
	return found


## Times each surface is drawn: once, and once more for every following pass (the ink line).
func _passes(node: GeometryInstance3D, mesh: Mesh) -> PackedInt32Array:
	var passes := PackedInt32Array()
	for i in mesh.get_surface_count():
		var paint := node.material_override
		if paint == null and node is MeshInstance3D:
			paint = (node as MeshInstance3D).get_surface_override_material(i)
		if paint == null:
			paint = mesh.surface_get_material(i)
		var times := 1
		while paint != null and paint.next_pass != null:
			times += 1
			paint = paint.next_pass
		passes.append(times)
	return passes


## A far block that is on show hides the cells it stands for (visibility_parent).
func _taken_over(node: GeometryInstance3D) -> bool:
	if node.visibility_parent.is_empty():
		return false
	var parent := node.get_node_or_null(node.visibility_parent) as GeometryInstance3D
	if parent == null:
		return false
	var away := (parent.global_transform * parent.get_aabb()).get_center().distance_to(_eye)
	return away >= parent.visibility_range_begin


func _in_frame(box: AABB) -> bool:
	for plane in _planes:
		if plane.is_point_over(box.get_support(-plane.normal)):
			return false
	return true


func _slices(box: AABB) -> int:
	var flat := Transform3D(_sun, Vector3.ZERO) * box
	var shade := Rect2(flat.position.x, flat.position.y, flat.size.x, flat.size.y)
	var count := 0
	for slice in _cascades:
		if slice.intersects(shade):
			count += 1
	return count


func _label(node: Node) -> String:
	var holder := node
	while holder != null:
		if holder.has_meta(&"rule_id"):
			return String(holder.get_meta(&"rule_id"))
		if holder is KitBuilding:
			return "building " + _bare(holder.name)
		if holder.get_parent() is ObjectPlacer or holder.get_parent() is GrassRing:
			break
		holder = holder.get_parent()
	if holder != null and holder.get_parent() is GrassRing:
		return "grass ring " + String(holder.get_parent().name)
	var shown := holder if holder != null else node
	# A node made in code without a name of its own is known by its model, or by its holder.
	if String(shown.name).begins_with("@") and shown.get_parent() != null:
		var mesh := _mesh_of(node as GeometryInstance3D)
		var file := mesh.resource_path.get_slice("::", 0).get_file().get_basename()
		return _bare(file if file != "" else String(shown.get_parent().name) + "/?")
	return _bare(shown.name)


## A name without the cell numbers and the level at its end.
static func _bare(text: String) -> String:
	var parts := text.split("_")
	while parts.size() > 1:
		var last := parts[-1]
		if last.is_valid_int() or last.begins_with("LOD") or last == "shadow":
			parts.remove_at(parts.size() - 1)
		else:
			break
	return "_".join(parts)


## The sides of a slice of the view as the sun sees it: (outward normal, distance) each.
func _sides(corners: PackedVector2Array) -> PackedVector3Array:
	var hull := Geometry2D.convex_hull(corners)
	var middle := Vector2.ZERO
	for corner in corners:
		middle += corner / corners.size()
	var sides := PackedVector3Array()
	for i in hull.size() - 1:
		var out := (hull[i + 1] - hull[i]).orthogonal().normalized()
		if out.dot(hull[i] - middle) < 0.0:
			out = -out
		sides.append(Vector3(out.x, out.y, out.dot(hull[i])))
	return sides


## How many slices of the view the shadow of `box` can fall in, by their true outline.
func _caught(box: AABB) -> int:
	var flat := Transform3D(_sun, Vector3.ZERO) * box
	var low := Vector2(flat.position.x, flat.position.y)
	var high := Vector2(flat.end.x, flat.end.y)
	var count := 0
	for sides in _outlines:
		var inside := Rect2(low, high - low).has_area()
		for side in sides:
			var near := Vector2(
				low.x if side.x > 0.0 else high.x, low.y if side.y > 0.0 else high.y
			)
			if near.dot(Vector2(side.x, side.y)) > side.z:
				inside = false
				break
		if inside:
			count += 1
	return count
