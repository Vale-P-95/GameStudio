## Plan of La Sentina di Wyrmcrest read from data: spaces, doorways, water heights and the things
## Wren can use (design/levels/stillmere/dungeon-sentina-wyrmcrest.md).
class_name SentinaLayout
extends RefCounted

const PATH := "res://src/levels/sentina/data/sentina_layout.json"
const SIDES: Array[StringName] = [&"west", &"east", &"north", &"south"]

var data: Dictionary


## Reads the plan; `path` lets a test give another one.
static func load_from(path: String = PATH) -> SentinaLayout:
	var layout := SentinaLayout.new()
	layout.data = JSON.parse_string(FileAccess.get_file_as_string(path))
	return layout


## The space with this id, empty if there is none.
func space(id: String) -> Dictionary:
	for entry: Dictionary in data["spaces"]:
		if entry["id"] == id:
			return entry
	return {}


## World height of the water at a named level: "low", "mid" or "high".
func water_height(level: String) -> float:
	return float(data["water"][level])


## Footprint of a space on the ground plane (x, z).
static func rect_of(entry: Dictionary) -> Rect2:
	var r: Array = entry["rect"]
	return Rect2(r[0], r[1], r[2] - r[0], r[3] - r[1])


## Which wall of `a` the space `b` touches, empty if they do not share an edge.
static func side_towards(a: Rect2, b: Rect2) -> StringName:
	if is_equal_approx(a.position.x, b.end.x):
		return &"west"
	if is_equal_approx(a.end.x, b.position.x):
		return &"east"
	if is_equal_approx(a.position.y, b.end.y):
		return &"north"
	if is_equal_approx(a.end.y, b.position.y):
		return &"south"
	return &""


## Doorways cut in one wall of a space: {from, to, y0, y1}, ordered along the wall.
func openings(id: String, side: StringName) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for link: Dictionary in data["links"]:
		var other := ""
		if link["a"] == id:
			other = link["b"]
		elif link["b"] == id:
			other = link["a"]
		if other != "" and side_towards(rect_of(space(id)), rect_of(space(other))) == side:
			found.append(link)
	found.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x["from"] < y["from"])
	return found


## Pieces of floor left after cutting the pits out of a space.
func floor_rects(entry: Dictionary) -> Array[Rect2]:
	var pieces: Array[Rect2] = [rect_of(entry)]
	for pit: Dictionary in data["pits"]:
		if pit["space"] != entry["id"]:
			continue
		var hole := rect_of(pit)
		var next: Array[Rect2] = []
		for piece in pieces:
			next.append_array(_cut(piece, hole))
		pieces = next
	return pieces


static func _cut(piece: Rect2, hole: Rect2) -> Array[Rect2]:
	var cut := piece.intersection(hole)
	if not cut.has_area():
		return [piece]
	var parts: Array[Rect2] = [
		Rect2(piece.position.x, piece.position.y, cut.position.x - piece.position.x, piece.size.y),
		Rect2(cut.end.x, piece.position.y, piece.end.x - cut.end.x, piece.size.y),
		Rect2(cut.position.x, piece.position.y, cut.size.x, cut.position.y - piece.position.y),
		Rect2(cut.position.x, cut.end.y, cut.size.x, piece.end.y - cut.end.y),
	]
	return parts.filter(func(r: Rect2) -> bool: return r.size.x > 0.01 and r.size.y > 0.01)
