## Cuts the cards of the leaves on the shape drawn on them: the empty corners of a card are paid
## for as much as its leaf, and more so where cards lie one behind the other. The picture stays.
## The outlines (leaf_trim_outlines.json) hold everything the leaf shader draws, down to its small
## copies for far away; tools/art/leaf_outlines.py makes them.
extends RefCounted

const OUTLINES := "res://tools/godot/leaf_trim_outlines.json"
const SHEET := 2048.0
## Materials of the plants that wear the sheet of the leaves.
const LEAVES: Array[String] = ["foglie_alte.tres", "foglie_rupe.tres"]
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
## Two corners of a card nearer than this are the same one.
const SAME := 0.00001

## Share of the cards' surface kept, and cards cut, so far.
static var kept := 0.0
static var whole := 0.0
static var cut := 0
static var _pieces: Array[Dictionary] = []


## `mesh` with its leaves cut, or itself if it has none.
static func trim(mesh: Mesh) -> Mesh:
	_read()
	var made := ImporterMesh.new()
	var touched := false
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		var material := mesh.surface_get_material(i)
		if material != null and material.resource_path.get_file() in LEAVES:
			arrays = _cut(arrays)
			touched = true
		var format: int = (mesh as ArrayMesh).surface_get_format(i)
		made.add_surface(
			Mesh.PRIMITIVE_TRIANGLES,
			arrays,
			[],
			{},
			material,
			"",
			format & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		)
	if not touched:
		return mesh
	# As the importer does, so that the two are drawn alike from afar.
	made.generate_lods(60.0, 25.0, [])
	return made.get_mesh()


## The part of the convex `shape` between `low` and `high` along y.
static func band(shape: PackedVector2Array, low: float, high: float) -> PackedVector2Array:
	return _half(_half(shape, low, 1.0), high, -1.0)


static func _half(shape: PackedVector2Array, edge: float, side: float) -> PackedVector2Array:
	var left := PackedVector2Array()
	for i in shape.size():
		var a := shape[i]
		var b := shape[(i + 1) % shape.size()]
		var a_in := (a.y - edge) * side >= 0.0
		if a_in:
			left.append(a)
		if a_in != ((b.y - edge) * side >= 0.0):
			left.append(a.lerp(b, (edge - a.y) / (b.y - a.y)))
	return left


static func _read() -> void:
	if not _pieces.is_empty():
		return
	var told: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OUTLINES))
	for title: String in CORNERS:
		var box: Array = told[title]["riquadro"]
		var from := Vector2(box[0], box[1])
		var size := Vector2(box[2], box[3]) - from
		var shape := PackedVector2Array()
		for at: Array in told[title][str(CORNERS[title])]:
			shape.append((Vector2(at[0], at[1]) - from) / size)
		_pieces.append({"box": Rect2(from / SHEET, size / SHEET), "shape": shape})


static func _cut(arrays: Array) -> Array:
	var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var tangents: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var cards := _cards(places, uvs, indices)
	var at := PackedVector3Array()
	var facing := PackedVector3Array()
	var along := PackedFloat32Array()
	var tint := PackedColorArray()
	var spot := PackedVector2Array()
	var order := PackedInt32Array()
	for card: Dictionary in cards:
		var rows: Array = card["rows"]
		if rows.is_empty():
			# Not a strip of a piece to cut: it goes over as it is.
			var put := {}
			for old: int in card["indices"]:
				if not put.has(old):
					put[old] = at.size()
					at.append(places[old])
					facing.append(normals[old])
					along.append_array(tangents.slice(old * 4, old * 4 + 4))
					tint.append(colors[old])
					spot.append(uvs[old])
				order.append(put[old])
			continue
		cut += 1
		var box: Rect2 = card["piece"]["box"]
		var turned: bool = card["turned"]
		for r in rows.size() - 1:
			var a: int = rows[r][0]
			var b: int = rows[r][1]
			var c: int = rows[r + 1][0]
			var d: int = rows[r + 1][1]
			var low := (uvs[a].y - box.position.y) / box.size.y
			var high := (uvs[c].y - box.position.y) / box.size.y
			var shape := band(card["piece"]["shape"], low, high)
			whole += high - low
			if shape.size() < 3:
				continue
			kept += _area(shape)
			var first := at.size()
			for corner in shape:
				var s := clampf(corner.x, 0.0, 1.0)
				var t := clampf((corner.y - low) / (high - low), 0.0, 1.0)
				at.append(places[a].lerp(places[b], s).lerp(places[c].lerp(places[d], s), t))
				facing.append(
					(
						normals[a]
						. lerp(normals[b], s)
						. lerp(normals[c].lerp(normals[d], s), t)
						. normalized()
					)
				)
				var way := (
					_way(tangents, a)
					. lerp(_way(tangents, b), s)
					. lerp(_way(tangents, c).lerp(_way(tangents, d), s), t)
					. normalized()
				)
				along.append_array([way.x, way.y, way.z, tangents[a * 4 + 3]])
				tint.append(colors[a].lerp(colors[b], s).lerp(colors[c].lerp(colors[d], s), t))
				spot.append(uvs[a].lerp(uvs[b], s).lerp(uvs[c].lerp(uvs[d], s), t))
			var clockwise := _turn(shape) > 0.0
			for i in range(1, shape.size() - 1):
				var pair := [i, i + 1] if clockwise != turned else [i + 1, i]
				order.append_array([first, first + pair[0], first + pair[1]])
	var made: Array = []
	made.resize(Mesh.ARRAY_MAX)
	made[Mesh.ARRAY_VERTEX] = at
	made[Mesh.ARRAY_NORMAL] = facing
	made[Mesh.ARRAY_TANGENT] = along
	made[Mesh.ARRAY_COLOR] = tint
	made[Mesh.ARRAY_TEX_UV] = spot
	made[Mesh.ARRAY_INDEX] = order
	return made


## The strips the leaves are made of. "rows": the two corners of each row from the root to the tip,
## left one first; none if it is not to be cut. "turned": which way its triangles go around.
static func _cards(
	places: PackedVector3Array, uvs: PackedVector2Array, indices: PackedInt32Array
) -> Array[Dictionary]:
	var up := PackedInt32Array(range(places.size()))
	# The importer splits a corner whose two triangles have other tangents: here it is one again.
	var known := {}
	for i in places.size():
		var key := [places[i], uvs[i]]
		if known.has(key):
			up[i] = known[key]
		else:
			known[key] = i
	for i in range(0, indices.size(), 3):
		var top := _top(up, indices[i])
		up[_top(up, indices[i + 1])] = top
		up[_top(up, indices[i + 2])] = _top(up, top)
	var by_top := {}
	for i in range(0, indices.size(), 3):
		var own: PackedInt32Array = by_top.get_or_add(_top(up, indices[i]), PackedInt32Array())
		own.append_array([indices[i], indices[i + 1], indices[i + 2]])
		by_top[_top(up, indices[i])] = own
	var cards: Array[Dictionary] = []
	for top: int in by_top:
		cards.append(_card(by_top[top], uvs, known, places))
	return cards


static func _card(
	own: PackedInt32Array, uvs: PackedVector2Array, known: Dictionary, places: PackedVector3Array
) -> Dictionary:
	var card := {"indices": own, "rows": [], "piece": {}, "turned": false}
	var corners: Array[int] = []
	var middle := Vector2.ZERO
	for i in own:
		var one: int = known[[places[i], uvs[i]]]
		if one not in corners:
			corners.append(one)
			middle += uvs[one]
	middle /= corners.size()
	for piece in _pieces:
		if (piece["box"] as Rect2).has_point(middle):
			card["piece"] = piece
	# A strip of n quads has 2n + 2 corners and 2n triangles.
	if card["piece"].is_empty() or own.size() / 3 != corners.size() - 2:
		return card
	corners.sort_custom(func(a: int, b: int) -> bool: return uvs[a].y < uvs[b].y)
	var rows: Array = []
	for i in range(0, corners.size() - 1, 2):
		var a := corners[i]
		var b := corners[i + 1]
		if absf(uvs[a].y - uvs[b].y) > SAME * 20.0 or absf(uvs[a].x - uvs[b].x) < SAME:
			return card
		rows.append([a, b] if uvs[a].x < uvs[b].x else [b, a])
	card["rows"] = rows
	card["turned"] = _turn(PackedVector2Array([uvs[own[0]], uvs[own[1]], uvs[own[2]]])) < 0.0
	return card


static func _top(up: PackedInt32Array, i: int) -> int:
	while up[i] != i:
		i = up[i]
	return i


static func _way(tangents: PackedFloat32Array, i: int) -> Vector3:
	return Vector3(tangents[i * 4], tangents[i * 4 + 1], tangents[i * 4 + 2])


## Twice the area of `shape`, with the sign of the way it goes around.
static func _turn(shape: PackedVector2Array) -> float:
	var sum := 0.0
	for i in shape.size():
		sum += shape[i].cross(shape[(i + 1) % shape.size()])
	return sum


static func _area(shape: PackedVector2Array) -> float:
	return absf(_turn(shape)) * 0.5
