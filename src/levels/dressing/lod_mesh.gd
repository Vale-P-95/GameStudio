## Joins the levels of detail of a model, one GLB per level, in a single mesh: the engine then
## picks the level by distance, and one node or one MultiMesh is enough.
class_name LodMesh
extends RefCounted

## World size of a pixel one metre away, for a 65 degree camera on a 1080 line screen.
const PIXEL_AT_ONE_METRE := 0.00118
## Distance (m) from which a plant that stands alone uses a list of its own (_one_by_one).
const FIRST := 0.01
const SPARE := 1.2
## The vertices take 16 bits a coordinate (a tenth of a millimetre on a bush), as those of the
## imported models do: the card reads millions of them a frame, in every pass, and the data of the
## gradual change must not make each one heavier than before.
const PACKED := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES


## Adds to `joined` the surfaces of `levels` (finest first): the vertices of every level in one
## array, and one index list per level. `ends`: distance (m) where each level gives way to the
## next. `part` keeps only the surfaces whose material has that name; empty keeps them all.
## `gradual`: the levels change over stem by stem (GradualLevels). Each list then holds the
## farther levels too, because the far plants of a cell are already past the distance of the near
## ones; the material must read gradual.gdshaderinc.
## `whole`: square metres of the part in the finest level of the model, when `levels` starts from
## a farther one: the parts must be as wide as in the mesh that has them all.
## `alone`: the mesh is for nodes with one plant each. The farther level then joins the list only
## shortly before the plant starts to change, and until there costs nothing.
static func join(
	joined: ArrayMesh,
	levels: Array[Mesh],
	ends: Array,
	part: String = "",
	gradual := false,
	alone := false,
	whole := 0.0
) -> void:
	if gradual:
		levels = levels.slice(0, ends.size() + 1)
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var lists: Array[PackedInt32Array] = []
	var ways := PackedByteArray()
	var spans := PackedByteArray()
	for level in levels.size():
		var source := levels[level]
		var own := area_of(source, part) if gradual else 0.0
		whole = maxf(whole, own)
		var list := PackedInt32Array()
		for i in source.get_surface_count():
			var paint := source.surface_get_material(i)
			if not _is_part(paint, part):
				continue
			var arrays := source.surface_get_arrays(i)
			if gradual:
				var span := Vector2(
					float(ends[level - 1]) if level > 0 else 0.0,
					float(ends[level]) if level < ends.size() else 0.0
				)
				var wider := GradualLevels.cover(whole, own)
				GradualLevels.dress(arrays, span, 1.0, wider, part == "bark")
				ways.append_array(arrays[Mesh.ARRAY_CUSTOM2])
				spans.append_array(arrays[Mesh.ARRAY_CUSTOM3])
			for index: int in arrays[Mesh.ARRAY_INDEX]:
				list.append(index + verts.size())
			verts.append_array(arrays[Mesh.ARRAY_VERTEX])
			normals.append_array(arrays[Mesh.ARRAY_NORMAL])
			if arrays[Mesh.ARRAY_COLOR] != null:
				colors.append_array(arrays[Mesh.ARRAY_COLOR])
			if arrays[Mesh.ARRAY_TEX_UV] != null:
				uvs.append_array(arrays[Mesh.ARRAY_TEX_UV])
		# A part that a far level drops becomes one triangle without area.
		lists.append(list if not list.is_empty() else PackedInt32Array([0, 0, 0]))
	if verts.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	if colors.size() == verts.size():
		arrays[Mesh.ARRAY_COLOR] = colors
	if uvs.size() == verts.size():
		arrays[Mesh.ARRAY_TEX_UV] = uvs
	if gradual:
		arrays[Mesh.ARRAY_CUSTOM2] = ways
		arrays[Mesh.ARRAY_CUSTOM3] = spans
	var singles := lists.duplicate()
	if gradual:
		for i in range(lists.size() - 2, -1, -1):
			lists[i] = singles[i] + lists[i + 1]
	arrays[Mesh.ARRAY_INDEX] = lists[0]
	var lods := {}
	if gradual and alone:
		# The engine refuses a list that is not shorter than the first.
		arrays[Mesh.ARRAY_INDEX] = lists[0] + PackedInt32Array([0, 0, 0])
		lods = _one_by_one(singles, ends, _reach_of(verts))
		joined.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods, GradualLevels.FORMAT | PACKED
		)
		return
	for i in ends.size():
		# The engine refuses a level that is not lighter than the finest one.
		if lists[i + 1].size() < lists[0].size():
			var end := float(ends[i]) * (GradualLevels.LATER if gradual else 1.0)
			lods[end * PIXEL_AT_ONE_METRE] = lists[i + 1]
	var format := GradualLevels.FORMAT if gradual else 0
	joined.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods, format | PACKED)


## The same mesh with its vertices packed (PACKED), and each of them once: a corner that several
## triangles share is worked out once. For meshes of one surface made in code.
static func packed(mesh: ArrayMesh) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.create_from(mesh, 0)
	tool.index()
	return tool.commit(null, PACKED)


## `near` with the simpler model `far` inside, in the paint of `near`: the engine draws it from
## `from` metres on. For a model of one surface, exported once per level.
static func with_far(near: Mesh, far: Mesh, from: float) -> Mesh:
	if near == null or far == null or near.get_surface_count() * far.get_surface_count() != 1:
		return near
	var arrays := near.surface_get_arrays(0)
	var farther := far.surface_get_arrays(0)
	var count: int = arrays[Mesh.ARRAY_VERTEX].size()
	for kind in [
		Mesh.ARRAY_VERTEX,
		Mesh.ARRAY_NORMAL,
		Mesh.ARRAY_TANGENT,
		Mesh.ARRAY_COLOR,
		Mesh.ARRAY_TEX_UV
	]:
		if (arrays[kind] == null) != (farther[kind] == null):
			return near
		if arrays[kind] != null:
			arrays[kind].append_array(farther[kind])
	var list := PackedInt32Array()
	for index: int in farther[Mesh.ARRAY_INDEX]:
		list.append(index + count)
	if list.size() >= arrays[Mesh.ARRAY_INDEX].size():
		return near
	var both := ArrayMesh.new()
	both.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES, arrays, [], {from * PIXEL_AT_ONE_METRE: list}, PACKED
	)
	both.surface_set_material(0, near.surface_get_material(0))
	return both


## The lists of a plant that stands alone: a level, then that level and the next while the one
## turns into the other, then the next. The engine measures from the box of the plant and the
## shader from its foot, up to `reach` farther away.
static func _one_by_one(singles: Array[PackedInt32Array], ends: Array, reach: float) -> Dictionary:
	var lods := {}
	var from := FIRST
	for i in singles.size():
		lods[from * PIXEL_AT_ONE_METRE] = singles[i]
		if i < ends.size() and i + 1 < singles.size():
			var end := float(ends[i])
			lods[maxf(end * GradualLevels.FROM - reach, from) * PIXEL_AT_ONE_METRE] = (
				singles[i] + singles[i + 1]
			)
			from = end * GradualLevels.LATER
	return lods


## How much farther from the eye the foot of a plant is than its box: half of its width, and a
## little more for an eye on a hill.
static func _reach_of(points: PackedVector3Array) -> float:
	var widest := 0.0
	for at in points:
		widest = maxf(widest, Vector2(at.x, at.z).length_squared())
	return SPARE * sqrt(widest) + SPARE


## Square metres of the surfaces of `source` that belong to `part`.
static func area_of(source: Mesh, part: String) -> float:
	var own := 0.0
	for i in source.get_surface_count() if source != null else 0:
		if _is_part(source.surface_get_material(i), part):
			own += GradualLevels.area(source.surface_get_arrays(i))
	return own


static func _is_part(paint: Material, part: String) -> bool:
	return part == "" or (paint != null and paint.resource_name == part)


## A scattered patch with its thinner levels inside: `steps` are those of GrassMeshes.THINNER
## (from (m), one blade kept in, width), `finest` how many levels to skip. The levels share their
## blades: the ones that stay widen while the others lie down, one at a time.
static func thin_out(whole: ArrayMesh, steps: Array, finest: int) -> ArrayMesh:
	var arrays := whole.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ways := PackedByteArray()
	var spans := PackedByteArray()
	ways.resize(points.size() * 8)
	spans.resize(points.size() * 4)
	var lists: Array[PackedInt32Array] = []
	for i in steps.size() + 1:
		lists.append(PackedInt32Array())
	var width := float(steps[finest - 1][2]) if finest > 0 else 1.0
	var blade := 0
	for list: PackedInt32Array in ThinMesh.blades(arrays):
		var stays := 0
		while stays < steps.size() and blade % int(steps[stays][1]) == 0:
			stays += 1
		for i in stays + 1:
			lists[i].append_array(list)
		var middle := Vector3.ZERO
		var corners: Dictionary[int, bool] = {}
		for v in list:
			corners[v] = true
		for v in corners:
			middle += points[v] / corners.size()
		var turn := fposmod(blade * GradualLevels.GOLDEN, 1.0)
		for v in corners:
			var way := (middle - points[v]) * Vector3(1.0, 0.0, 1.0) * width
			points[v] -= way * (1.0 - 1.0 / width)
			ways.encode_half(v * 8, way.x)
			ways.encode_half(v * 8 + 4, way.z)
			ways.encode_half(v * 8 + 6, 1.0 + width)
			if stays < steps.size():
				var gone := GradualLevels.moment(steps[stays][0], 0.75 * turn)
				spans.encode_half(v * 4 + 2, gone)
		blade += 1
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_CUSTOM2] = ways
	arrays[Mesh.ARRAY_CUSTOM3] = spans
	arrays[Mesh.ARRAY_INDEX] = lists[finest]
	var lods := {}
	for i in range(finest, steps.size()):
		lods[float(steps[i][0]) * GradualLevels.LATER * PIXEL_AT_ONE_METRE] = lists[i + 1]
	var thin := ArrayMesh.new()
	thin.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods, GradualLevels.FORMAT | PACKED
	)
	return thin
