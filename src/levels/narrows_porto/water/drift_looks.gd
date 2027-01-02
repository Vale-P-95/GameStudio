## What the things in the water look like, made of what the harbour already has: the casks by the
## inn, its boards and its sackcloth. One mesh for each kind, shared by all that are alike.
class_name DriftLooks
extends RefCounted

const ART := "res://assets/art/environments/narrows_porto/"
const CASKS := ART + "locanda_fuori.glb"
const CASK_NODE := "BottiFuori"
const BOARD := ART + "legno.tres"
const CLOTH := ART + "tela_sacco.tres"
const SLAT := 0.018
const SLATS := 4
const GAP := 0.012

static var _made: Dictionary[String, Mesh] = {}


## The look of `kind`, of this `stuff`.
static func of(kind: String, stuff: DriftStuff) -> MeshInstance3D:
	if not _made.has(kind):
		if stuff.form == DriftStuff.Form.CASK:
			_made[kind] = _cask()
		elif kind.begins_with("cassa"):
			_made[kind] = _crate(stuff.size)
		elif kind.begins_with("sacco"):
			_made[kind] = _sack(stuff.size)
		else:
			_made[kind] = _boards([AABB(-stuff.size * 0.5, stuff.size)])
	var drawn := MeshInstance3D.new()
	drawn.mesh = _made[kind]
	return drawn


## One of the two casks by the inn, laid along x.
static func _cask() -> Mesh:
	var place: Node3D = load(CASKS).instantiate()
	var pair: MeshInstance3D = place.find_child(CASK_NODE, true, false)
	var room := pair.get_aabb()
	var middle := room.get_center().x
	var out := ArrayMesh.new()
	# The first of them, and its own middle.
	var centre := Vector3(room.position.x + room.size.z * 0.5, room.get_center().y, 0.0)
	centre.z = room.get_center().z
	var laid := Transform3D(Basis(Vector3.BACK, -PI * 0.5), Vector3.ZERO)
	laid = laid * Transform3D(Basis.IDENTITY, -centre)
	for surface in pair.mesh.get_surface_count():
		var arrays := pair.mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var corners: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var kept := PackedInt32Array()
		for i in range(0, corners.size(), 3):
			if points[corners[i]].x < middle:
				kept.append_array([corners[i], corners[i + 1], corners[i + 2]])
		arrays[Mesh.ARRAY_INDEX] = kept
		var whole := ArrayMesh.new()
		whole.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var tool := SurfaceTool.new()
		tool.append_from(whole, 0, laid)
		tool.commit(out)
		# The model carries only the names of the harbour's materials.
		var title := pair.get_active_material(surface).resource_name
		out.surface_set_material(surface, load(ART + title + ".tres"))
	place.free()
	return out


## Slats nailed on four posts: the water comes in between them.
static func _crate(size: Vector3) -> Mesh:
	var parts: Array[AABB] = []
	var half := size * 0.5
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var post := Vector3(0.045, size.y - SLAT * 2.0, 0.045)
			var at := Vector3(x * (half.x - SLAT - 0.0225), 0.0, z * (half.z - SLAT - 0.0225))
			parts.append(AABB(at - post * 0.5, post))
	for i in SLATS:
		var high := size.y / SLATS
		var low := -half.y + i * high
		for to: float in [-1.0, 1.0]:
			var long := Vector3(size.x, high - GAP, SLAT)
			parts.append(AABB(Vector3(-half.x, low, to * (half.z - SLAT * 0.5) - SLAT * 0.5), long))
			var short := Vector3(SLAT, high - GAP, size.z - SLAT * 2.0)
			var side := to * (half.x - SLAT * 0.5) - SLAT * 0.5
			parts.append(AABB(Vector3(side, low, -half.z + SLAT), short))
			var wide := size.z / SLATS
			var lid := Vector3(size.x - 0.004, SLAT, wide - GAP)
			var over := to * (half.y - SLAT * 0.5) - SLAT * 0.5
			parts.append(AABB(Vector3(-half.x + 0.002, over, -half.z + i * wide), lid))
	return _boards(parts)


## Boxes of wood, with the grain along their longest side.
static func _boards(parts: Array[AABB]) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in parts:
		var long := part.size.max_axis_index()
		for axis in 3:
			for to: float in [-1.0, 1.0]:
				_side(tool, part, axis, to, long)
	tool.generate_tangents()
	tool.set_material(load(BOARD))
	return tool.commit()


static func _side(tool: SurfaceTool, part: AABB, axis: int, to: float, long: int) -> void:
	var u := (axis + 1) % 3
	var v := (axis + 2) % 3
	var out := Vector3.ZERO
	out[axis] = to
	var centre := part.get_center()
	var turns := [0, 1, 2, 0, 2, 3] if to < 0.0 else [0, 2, 1, 0, 3, 2]
	for turn: int in turns:
		var at := centre
		at[axis] += to * part.size[axis] * 0.5
		at[u] += part.size[u] * (0.5 if turn in [1, 2] else -0.5)
		at[v] += part.size[v] * (0.5 if turn in [2, 3] else -0.5)
		var along := at[long] if axis != long else at[u]
		var across := at[v] if u == long or axis == long else at[u]
		tool.set_normal(out)
		tool.set_uv(Vector2(along, across + part.position.y * 1.7))
		tool.add_vertex(at)


## A full sack lying down.
static func _sack(size: Vector3) -> Mesh:
	var tool := SurfaceTool.new()
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	ball.radial_segments = 28
	ball.rings = 14
	var arrays := ball.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in points.size():
		var p := points[i] * 2.0
		# Full of salt: square shoulders, and folds toward the tied end.
		p = Vector3(_plump(p.x), _plump(p.y), _plump(p.z)) * 0.5
		p.y += 0.02 * sin(p.x * 23.0) * sin(p.z * 17.0)
		points[i] = p * size
	arrays[Mesh.ARRAY_VERTEX] = points
	tool.create_from_arrays(arrays)
	tool.generate_normals()
	tool.generate_tangents()
	tool.set_material(load(CLOTH))
	return tool.commit()


static func _plump(of_one: float) -> float:
	return signf(of_one) * pow(absf(of_one), 0.72)
