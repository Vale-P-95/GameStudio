## Cuts the cards of the leaves on the shape drawn on them: the empty corners of a card are paid
## for as much as its leaf, and more so where cards lie one behind the other. The picture stays.
## The outlines (leaf_outlines.json) hold everything the leaf shader draws, down to its small
## copies for far away; tools/art/leaf_outlines.py makes them.
extends RefCounted

const OUTLINES := "res://src/levels/narrows_porto/riva/leaf_outlines.json"
const SHEET := 2048.0
## Meta of a mesh whose leaves were cut by leaf_import.gd: its triangles before the cut.
const DRAWN := &"triangles_drawn"
## Materials of the plants that wear the sheet of the leaves.
## Not the needles of the pines ("foglie_alte"): cutting them saved nothing on the PC.
const LEAVES: Array[String] = ["foglie_rupe"]
## Corners of the outline of each piece: as few as cut enough. A card has four.
const CORNERS := {
	"ginestrone_a": 4,
	"ginestrone_b": 4,
	"spiga": 4,
	"erica_a": 6,
	"erica_b": 6,
	"aghi_a": 6,
	"aghi_b": 6,
	"aghi_lontani": 6,
}
## How far over the edge of a piece a corner may lie and still be of that piece.
const OVER := 0.0005

## Share of the cards' surface kept, and triangles cut, so far. Only of the nearest level.
static var kept := 0.0
static var whole := 0.0
static var cut := 0
static var _pieces: Array[Dictionary] = []

## A surface being cut, and the corners old and new that its levels share.
var _from: Array
var _places := PackedVector3Array()
var _normals := PackedVector3Array()
var _tangents := PackedFloat32Array()
var _colors := PackedColorArray()
var _uvs := PackedVector2Array()
var _known := {}


## `mesh` with its leaves cut, or itself if it has none. Every triangle is cut where it lies, in
## the near mesh and in each of its far levels: what is left is on the very same surface.
static func trim(mesh: ArrayMesh) -> ArrayMesh:
	_read()
	var touched := false
	for i in mesh.get_surface_count():
		touched = touched or _wears_leaves(mesh, i)
	if not touched:
		return mesh
	var made := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		var levels := _levels(mesh, i)
		if _wears_leaves(mesh, i):
			var leaves := new()
			leaves._from = arrays
			var near: PackedInt32Array = leaves._cut(arrays[Mesh.ARRAY_INDEX], true)
			for edge: float in levels:
				levels[edge] = leaves._cut(levels[edge], false)
			arrays = leaves._arrays(near)
		var pressed := mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], levels, pressed)
		made.surface_set_material(i, mesh.surface_get_material(i))
		made.surface_set_name(i, mesh.surface_get_name(i))
	made.resource_name = mesh.resource_name
	# The trunks throw their shadow with it; the leaves, cut out by their shader, do not use it.
	made.shadow_mesh = mesh.shadow_mesh
	return made


## The part of the triangle `corners` inside the convex `shape`, as weights of its three corners.
static func clip(corners: PackedVector2Array, shape: PackedVector2Array) -> PackedVector3Array:
	var left := PackedVector3Array([Vector3.RIGHT, Vector3.UP, Vector3.BACK])
	var side := signf(_turn(shape))
	for i in shape.size():
		var from := shape[i]
		var way := (shape[(i + 1) % shape.size()] - from) * side
		var before := left
		left = PackedVector3Array()
		for k in before.size():
			var a := before[k]
			var b := before[(k + 1) % before.size()]
			var a_in := way.cross(_at(corners, a) - from)
			var b_in := way.cross(_at(corners, b) - from)
			if a_in >= 0.0:
				left.append(a)
			if (a_in >= 0.0) != (b_in >= 0.0):
				left.append(a.lerp(b, a_in / (a_in - b_in)))
		if left.size() < 3:
			return PackedVector3Array()
	return left


static func _at(corners: PackedVector2Array, weights: Vector3) -> Vector2:
	return corners[0] * weights.x + corners[1] * weights.y + corners[2] * weights.z


static func _wears_leaves(mesh: ArrayMesh, i: int) -> bool:
	var material := mesh.surface_get_material(i)
	if material == null:
		return false
	# Fresh from the importer it has only a name; dressed by ShorePlants, only a file.
	return (
		material.resource_name in LEAVES
		or material.resource_path.get_file().get_basename() in LEAVES
	)


## The far levels of a surface: from which length of an edge on, and the corners of each.
static func _levels(mesh: ArrayMesh, i: int) -> Dictionary:
	var levels := {}
	var short := mesh.surface_get_array_len(i) <= 65536
	for level: Dictionary in RenderingServer.mesh_get_surface(mesh.get_rid(), i).get("lods", []):
		var bytes: PackedByteArray = level["index_data"]
		var order := PackedInt32Array()
		if short:
			order.resize(bytes.size() / 2)
			for k in order.size():
				order[k] = bytes.decode_u16(k * 2)
		else:
			order = bytes.to_int32_array()
		levels[level["edge_length"]] = order
	return levels


static func _read() -> void:
	if not _pieces.is_empty():
		return
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OUTLINES))
	for title: String in CORNERS:
		var box: Array = told[title]["riquadro"]
		var from := Vector2(box[0], box[1]) / SHEET
		var shape := PackedVector2Array()
		for at: Array in told[title][str(CORNERS[title])]:
			shape.append(Vector2(at[0], at[1]) / SHEET)
		_pieces.append({"box": Rect2(from, Vector2(box[2], box[3]) / SHEET - from), "shape": shape})


## The outline of the piece the whole triangle lies on; none if it is not to be cut.
static func _outline(corners: PackedVector2Array) -> PackedVector2Array:
	for piece in _pieces:
		var box := (piece["box"] as Rect2).grow(OVER)
		if box.has_point(corners[0]) and box.has_point(corners[1]) and box.has_point(corners[2]):
			return piece["shape"]
	return PackedVector2Array()


## Twice the area of `shape`, with the sign of the way it goes around.
static func _turn(shape: PackedVector2Array) -> float:
	var sum := 0.0
	for i in shape.size():
		sum += shape[i].cross(shape[(i + 1) % shape.size()])
	return sum


## The triangles of `order`, cut.
func _cut(order: PackedInt32Array, counted: bool) -> PackedInt32Array:
	var uvs: PackedVector2Array = _from[Mesh.ARRAY_TEX_UV]
	var left := PackedInt32Array()
	for i in range(0, order.size(), 3):
		var own := order.slice(i, i + 3)
		var corners := PackedVector2Array([uvs[own[0]], uvs[own[1]], uvs[own[2]]])
		var part := PackedVector3Array([Vector3.RIGHT, Vector3.UP, Vector3.BACK])
		var shape := _outline(corners)
		if not shape.is_empty():
			part = clip(corners, shape)
			if counted:
				cut += 1
				whole += absf(_turn(corners))
				kept += _share(corners, part)
		for k in range(1, part.size() - 1):
			for weights: Vector3 in [part[0], part[k], part[k + 1]]:
				left.append(_corner(own, weights))
	return left


static func _share(corners: PackedVector2Array, part: PackedVector3Array) -> float:
	var shape := PackedVector2Array()
	for weights in part:
		shape.append(_at(corners, weights))
	return absf(_turn(shape))


## The corner at `weights` of the triangle `own`: the old one if it is one, else a new one between
## the three. Two triangles that share an edge share the corners on it.
func _corner(own: PackedInt32Array, weights: Vector3) -> int:
	var places: PackedVector3Array = _from[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = _from[Mesh.ARRAY_NORMAL]
	var tangents: PackedFloat32Array = _from[Mesh.ARRAY_TANGENT]
	var colors: PackedColorArray = _from[Mesh.ARRAY_COLOR]
	var uvs: PackedVector2Array = _from[Mesh.ARRAY_TEX_UV]
	var place := Vector3.ZERO
	var normal := Vector3.ZERO
	var tangent := Vector3.ZERO
	var color := Color(0.0, 0.0, 0.0, 0.0)
	var uv := Vector2.ZERO
	for k in 3:
		var i := own[k]
		place += places[i] * weights[k]
		normal += normals[i] * weights[k]
		tangent += Vector3(tangents[i * 4], tangents[i * 4 + 1], tangents[i * 4 + 2]) * weights[k]
		color += colors[i] * weights[k]
		uv += uvs[i] * weights[k]
	var hand := tangents[own[0] * 4 + 3]
	normal = normal.normalized()
	tangent = tangent.normalized()
	var key := [
		place.snappedf(0.00001),
		uv.snappedf(0.000001),
		normal.snappedf(0.001),
		tangent.snappedf(0.001),
		hand
	]
	if _known.has(key):
		return _known[key]
	_known[key] = _places.size()
	_places.append(place)
	_normals.append(normal)
	_tangents.append_array([tangent.x, tangent.y, tangent.z, hand])
	_colors.append(color)
	_uvs.append(uv)
	return _known[key]


func _arrays(order: PackedInt32Array) -> Array:
	var made: Array = []
	made.resize(Mesh.ARRAY_MAX)
	made[Mesh.ARRAY_VERTEX] = _places
	made[Mesh.ARRAY_NORMAL] = _normals
	made[Mesh.ARRAY_TANGENT] = _tangents
	made[Mesh.ARRAY_COLOR] = _colors
	made[Mesh.ARRAY_TEX_UV] = _uvs
	made[Mesh.ARRAY_INDEX] = order
	return made
