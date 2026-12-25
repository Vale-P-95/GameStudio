## Where the weapons of each land are found, bought and given
## (design/mechanics/armi-oggetti-valuta.md §15). Read once from weapon_finds.json:
## static data, the player's side is in Arsenal.
class_name WeaponFindsData
extends RefCounted

const PATH := "res://src/resources/weapons/regional/weapon_finds.json"
const WEAPON := "res://src/resources/weapons/regional/%s.tres"
## The bundles, the baskets and the hidden cache of a land, in a file of its own.
const CONTAINERS := "res://src/levels/%s/data/%s_containers.json"

static var _file: Dictionary = {}
## Land -> its containers, read once.
static var _containers: Dictionary[String, Array] = {}


## The whole table.
static func table() -> Dictionary:
	if _file.is_empty():
		_file = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _file


## Id of the land whose layout is at `layout_path`: "stillmere", "eight_vales", ...
static func land_id(layout_path: String) -> String:
	return layout_path.get_file().trim_suffix("_layout.json")


## The entry of `land` ("stillmere", ...), empty for a land with no weapons of its own yet.
static func land(land_id: String) -> Dictionary:
	return table()["lands"].get(land_id, {})


## The containers of `land`, empty where none are placed yet. A row with "waits" has its place but
## not yet its prize (the unique weapon of its land is still to be made): it is left out.
static func containers(land_id: String) -> Array:
	if not _containers.has(land_id):
		var path := CONTAINERS % [land_id, land_id]
		var rows: Array = []
		if FileAccess.file_exists(path):
			rows = JSON.parse_string(FileAccess.get_file_as_string(path))["containers"]
			rows = rows.filter(func(row: Dictionary) -> bool: return not row.get("waits", false))
		_containers[land_id] = rows
	return _containers[land_id]


## The weapon with that id, for example "stillmere_boathook", or null.
static func weapon(id: StringName) -> Weapon:
	var path := WEAPON % id
	return load(path) as Weapon if ResourceLoader.exists(path) else null


## The land whose people live with `creature`, or "".
static func land_of(creature: StringName) -> String:
	for land_id: String in table()["lands"]:
		if (land(land_id)["pages"] as Array).has(String(creature)):
			return land_id
	return ""


## `amount` in the `rank`-th land played (0 is the first): coins grow by land.
static func scaled(amount: float, rank: int) -> int:
	return roundi(amount * pow(1.0 + float(table()["scale_per_land"]), rank))


## Every weapon id of `land_id` with where it comes from: find, chest, cache, shop or major.
static func sources(land_id: String) -> Dictionary[StringName, String]:
	var out: Dictionary[StringName, String] = {}
	var entry := land(land_id)
	for row: Dictionary in entry.get("finds", []):
		out[StringName(row["weapon"])] = "find"
	for row: Dictionary in entry.get("chests", []):
		for key: String in ["weapon", "also"]:
			if row.has(key):
				out[StringName(row[key])] = "chest"
	for row: Dictionary in containers(land_id):
		if row.has("weapon"):
			out[StringName(row["weapon"])] = "cache"
	for row: Dictionary in entry.get("shop", {}).get("goods", []):
		out[StringName(row["weapon"])] = "major" if row.get("major", false) else "shop"
	return out
