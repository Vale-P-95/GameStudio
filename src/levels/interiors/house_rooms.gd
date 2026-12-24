## Which rooms stand behind the doors of the houses of a level, read from its `*_rooms.json`.
##
## The file has two parts. `kinds` holds, for every house of a kind, one entry per leaf in the
## order of its `doors`: the room, the name of the exit behind the leaf (`way`), how far from the
## leaf Wren stands (`step`) and how much lower the ground is (`drop`). `places` does the same for
## the one house that stands at [x, z]. A house that is not listed stays shut.
class_name HouseRooms
extends RefCounted

## A house of `places` is the one that stands this close to its place (m).
const SAME_PLACE := 3.0


## The houses of `objects` with a furnished inside, each with its doors in meta "doors".
static func furnish(objects: ObjectPlacer, path: String) -> Array[Node3D]:
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var houses: Array[Node3D] = []
	for house in objects.buildings():
		var at := Vector2(house.position.x, house.position.z)
		var ways := ways_of(table, house.name, at, house.get_meta(&"doors"))
		if not ways.is_empty():
			house.set_meta(&"doors", ways)
			houses.append(house)
	return houses


## The door entries of a house joined with the rooms behind them, leaf by leaf; empty if the
## house stays shut. A house named in `places` by where it stands wins over its kind.
static func ways_of(table: Dictionary, house: String, at: Vector2, doors: Array) -> Array:
	var behind: Array = []
	for kind: String in table["kinds"]:
		if house.begins_with(kind + "_") and house.trim_prefix(kind + "_").is_valid_int():
			behind = table["kinds"][kind]
	for place: Dictionary in table["places"]:
		var spot := Vector2(float(place["x"]), float(place["z"]))
		if house.begins_with(String(place["k"])) and at.distance_to(spot) < SAME_PLACE:
			behind = place["ways"]
	var ways: Array = []
	for i in mini(behind.size(), doors.size()):
		ways.append((doors[i] as Dictionary).merged(behind[i], true))
	return ways
