# PROTOTYPE - NOT FOR PRODUCTION
class_name MeshClusters
extends RefCounted
## A surface of a mesh cut into groups of triangles that lie close, face the same way and have a
## similar UV density. One nearest distance per group is then enough, also for a long wall.
## Everything is in the space of the mesh, so it is made once for each mesh and kept
## as long as the mesh lives; what is kept never holds the mesh.
## Not thread-safe: main thread only.
##
## Example:
##   var clusters := MeshClusters.of(mesh, 0)
##   for i in range(1, clusters.count()): print(clusters.centres[i], clusters.sparse[i])

const MAX_CLUSTERS := 32
## A group with fewer triangles, or smaller than this share of the surface, is not cut again.
const MIN_TRIANGLES := 24
const MIN_SHARE := 0.12

## Index 0 is the whole surface, the groups start at 1.
var centres := PackedVector3Array()
var halves := PackedVector3Array()
## Middle normal of the group and the sine of the widest angle from it (1 = any direction).
var normals := PackedVector3Array()
var cones := PackedFloat32Array()
## Lowest s1 and lowest s2 of the triangles in the group (see NeededLevel).
var dense := PackedFloat32Array()
var sparse := PackedFloat32Array()
## Part of the UV plane that the group covers: for the pages of a virtual texture.
var uv_rects: Array[Rect2] = []
var triangles := PackedInt32Array()
## Share of the area where all three corners read one texel: the card reads level 0 there.
var one_texel_share := 0.0

static var _kept: Dictionary[String, MeshClusters] = {}
static var _owners: Dictionary[String, WeakRef] = {}  # the mesh of each
static var _prune_at := 256


## The groups of a surface, made at the first call. `channel` 1 reads UV2. `trim` is the share
## of the area, the sparsest, that may be ignored (0 = strict). `weights` multiplies the UVs
## before their density is measured: for a texture that is not square. Null without triangles or
## UVs. The first call reads the mesh back from the card: do it while loading. After a change of the
## mesh call forget(mesh).
static func of(
	mesh: Mesh, surface: int, channel := 0, trim := 0.0, weights := Vector2.ONE
) -> MeshClusters:
	var key := "%d/%d/%d/%.4f/%.3v" % [mesh.get_rid().get_id(), surface, channel, trim, weights]
	if not _kept.has(key):
		if _kept.size() >= _prune_at:
			prune()
			_prune_at = maxi(256, _kept.size() * 2)
		_kept[key] = _make(mesh, surface, channel, trim, weights)
		_owners[key] = weakref(mesh)
	return _kept[key]


## One box facing every way with these densities, for what has no triangles of its own.
static func box(bounds: AABB, s1: float, s2: float) -> MeshClusters:
	var made := MeshClusters.new()
	made.centres.append(bounds.get_center())
	made.halves.append(bounds.size * 0.5)
	made.normals.append(Vector3.UP)
	made.cones.append(1.0)
	made.dense.append(s1)
	made.sparse.append(s2)
	made.uv_rects.append(Rect2(0.0, 0.0, 1.0, 1.0))
	made.triangles.append(0)
	return made


## Forgets the groups of one mesh, or of all.
static func forget(mesh: Mesh = null) -> void:
	for key: String in _kept.keys():
		if mesh == null or _owners[key].get_ref() == mesh:
			_kept.erase(key)
			_owners.erase(key)


## Forgets the groups of the meshes that are gone. SceneNeed does it by itself after an unload.
static func prune() -> void:
	for key: String in _kept.keys():
		if _owners[key].get_ref() == null:
			_kept.erase(key)
			_owners.erase(key)


## How many surfaces are kept.
static func kept() -> int:
	return _kept.size()


func count() -> int:
	return centres.size()


static func _make(
	mesh: Mesh, surface: int, channel: int, trim: float, weights: Vector2
) -> MeshClusters:
	if mesh is ArrayMesh:
		if (mesh as ArrayMesh).surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			return null
	var arrays := mesh.surface_get_arrays(surface)
	if arrays.is_empty():
		return null
	if channel == 1:
		arrays[Mesh.ARRAY_TEX_UV] = arrays[Mesh.ARRAY_TEX_UV2]
	var table := NeededLevel.triangle_table(arrays, weights)
	if table.is_empty():
		return null
	var maker := MeshClusters.new()
	maker._cut(arrays, table, trim)
	return maker


func _cut(arrays: Array, table: PackedFloat32Array, trim: float) -> void:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order := NeededLevel.triangle_order(arrays)
	var floor_of := _sparsest_kept(table, trim)
	var middles := PackedVector3Array()
	var faces := PackedVector3Array()
	var everything := PackedInt32Array()
	var buckets: Dictionary[int, PackedInt32Array] = {}
	@warning_ignore("integer_division")
	for row in table.size() / 4:
		var at := int(table[row * 4 + 3]) * 3
		var a := points[order[at]]
		var b := points[order[at + 1]]
		var c := points[order[at + 2]]
		middles.append((a + b + c) / 3.0)
		# Godot winds the front of a triangle clockwise.
		var face := (c - a).cross(b - a).normalized()
		faces.append(face)
		var sparsest := table[row * 4 + 2]
		if table[row * 4 + 1] < NeededLevel.TINY:
			one_texel_share += table[row * 4]
		everything.append(row)
		if sparsest < floor_of:
			continue
		var longest := face.abs().max_axis_index()
		var side := longest * 2 + (1 if face[longest] < 0.0 else 0)
		var octave := 0 if sparsest < NeededLevel.TINY else int(log(sparsest) / log(4.0)) + 40
		var key := octave * 8 + side
		if not buckets.has(key):
			buckets[key] = PackedInt32Array()
		buckets[key].append(row)
	var whole := 0.0
	for row in everything:
		whole += table[row * 4]
	one_texel_share /= whole
	var kept := PackedInt32Array()
	for rows: PackedInt32Array in buckets.values():
		kept.append_array(rows)
	var groups: Array[PackedInt32Array] = []
	groups.assign(buckets.values())
	if groups.size() > MAX_CLUSTERS:
		groups.assign([kept])
	_split(groups, middles)
	_add(kept, points, uvs, order, table, faces)
	for rows in groups:
		_add(rows, points, uvs, order, table, faces)


## The value of s2 under which triangles are ignored.
func _sparsest_kept(table: PackedFloat32Array, trim: float) -> float:
	if trim <= 0.0:
		return -1.0
	var pairs := PackedVector2Array()
	var total := 0.0
	for at in range(0, table.size(), 4):
		pairs.append(Vector2(table[at + 2], table[at]))
		total += table[at]
	pairs.sort()
	var passed := 0.0
	for pair in pairs:
		passed += pair.y
		if passed > total * trim:
			return pair.x
	return -1.0


## Halves the widest group again and again.
func _split(groups: Array[PackedInt32Array], middles: PackedVector3Array) -> void:
	var sizes: Array[Vector3] = []
	for rows in groups:
		sizes.append(_extent(rows, middles))
	var widest_of_all := 0.0
	for size in sizes:
		widest_of_all = maxf(widest_of_all, size[size.max_axis_index()])
	while groups.size() < MAX_CLUSTERS:
		var pick := -1
		var widest := widest_of_all * MIN_SHARE
		for i in groups.size():
			var longest := sizes[i][sizes[i].max_axis_index()]
			if longest > widest and groups[i].size() > MIN_TRIANGLES:
				widest = longest
				pick = i
		if pick < 0:
			return
		var axis := sizes[pick].max_axis_index()
		var ranks := PackedVector2Array()
		for row in groups[pick]:
			ranks.append(Vector2(middles[row][axis], row))
		ranks.sort()
		var low := PackedInt32Array()
		var high := PackedInt32Array()
		@warning_ignore("integer_division")
		var middle := ranks.size() / 2
		for i in ranks.size():
			if i < middle:
				low.append(int(ranks[i].y))
			else:
				high.append(int(ranks[i].y))
		groups[pick] = low
		sizes[pick] = _extent(low, middles)
		groups.append(high)
		sizes.append(_extent(high, middles))


func _extent(rows: PackedInt32Array, middles: PackedVector3Array) -> Vector3:
	var low := Vector3.INF
	var high := -Vector3.INF
	for row in rows:
		low = low.min(middles[row])
		high = high.max(middles[row])
	return high - low


func _add(
	rows: PackedInt32Array,
	points: PackedVector3Array,
	uvs: PackedVector2Array,
	order: PackedInt32Array,
	table: PackedFloat32Array,
	faces: PackedVector3Array
) -> void:
	var low := Vector3.INF
	var high := -Vector3.INF
	var uv_low := Vector2.INF
	var uv_high := -Vector2.INF
	var densest := INF
	var sparsest := INF
	var sum := Vector3.ZERO
	for row in rows:
		var at := int(table[row * 4 + 3]) * 3
		for corner in 3:
			var vertex := order[at + corner]
			low = low.min(points[vertex])
			high = high.max(points[vertex])
			uv_low = uv_low.min(uvs[vertex])
			uv_high = uv_high.max(uvs[vertex])
		densest = minf(densest, table[row * 4 + 1])
		sparsest = minf(sparsest, table[row * 4 + 2])
		sum += faces[row]
	var axis := sum.normalized()
	var least := 1.0
	for row in rows:
		least = minf(least, axis.dot(faces[row]))
	centres.append((low + high) * 0.5)
	halves.append((high - low) * 0.5)
	normals.append(axis)
	# The small margin covers the rounding of 32-bit normals.
	cones.append(1.0 if least <= 0.0 else sqrt(maxf(0.0, 1.0 - least * least)) + 0.0005)
	dense.append(densest)
	sparse.append(sparsest)
	uv_rects.append(Rect2(uv_low, uv_high - uv_low))
	triangles.append(rows.size())
