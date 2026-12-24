## The land weapons in a level (design/mechanics/armi-oggetti-valuta.md §15): the ones left in
## the world, the long chests and the stall. Built by FieldInteraction from weapon_finds.json.
class_name WeaponFinds
extends Node3D

## Ray from this far above the terrain, to land on decks and docks.
const RAY_UP := 4.0
const WORLD_LAYER := 1
## Free of tall grass around a find or a chest, so that it shows from the path (m).
const CLEAR := 2.6

var land: String
var spots: Array[WeaponSpot] = []
var stall: WeaponStall
var _arsenal: Arsenal
var _ground: Callable
var _water_level: float


func build(
	land_id: String, arsenal: Arsenal, ground: Callable, water_level: float, player_layer: int
) -> void:
	land = land_id
	_arsenal = arsenal
	_ground = ground
	_water_level = water_level
	var entry := WeaponFindsData.land(land_id)
	for row: Dictionary in entry["finds"]:
		_add(WeaponSpot.create(row, false, player_layer), row)
	for row: Dictionary in entry["chests"]:
		_add(WeaponSpot.create(row, true, player_layer), row)
	stall = WeaponStall.create(land_id, entry["shop"], player_layer)
	stall.position = _place(entry["shop"])
	add_child(stall)


## Every place it takes up, as (x, z, radius), to keep the tall grass away.
static func clearings(land_id: String) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var entry := WeaponFindsData.land(land_id)
	for row: Dictionary in entry.get("finds", []) + entry.get("chests", []):
		out.append(Vector3(float(row["x"]), float(row["z"]), CLEAR))
	if entry.has("shop"):
		out.append(Vector3(float(entry["shop"]["x"]), float(entry["shop"]["z"]), 3.6))
	return out


## The same places as rows [x, z, radius] for the "trodden" list of a layout, free of plants.
static func footprints(land_id: String) -> Array:
	return clearings(land_id).map(func(at: Vector3) -> Array: return [at.x, at.y, at.z])


## Stands everything on what is really under it, once the land's bodies exist.
func settle() -> void:
	for spot in spots:
		spot.global_position.y = ground_under(spot.global_position)
	stall.global_position.y = ground_under(stall.global_position)
	stall.settle(ground_under)


## Height of the floor, deck or terrain at `at`, never under the water.
func ground_under(at: Vector3) -> float:
	var base := maxf(_ground.call(at.x, at.z), _water_level)
	var from := Vector3(at.x, base + RAY_UP, at.z)
	var query := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * (RAY_UP * 2.0), WORLD_LAYER
	)
	query.exclude = _own_bodies()
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return maxf(hit.position.y, _water_level) if not hit.is_empty() else base


## The find or chest `body` stands by, or null.
func in_reach(body: Node3D) -> WeaponSpot:
	for spot in spots:
		if not _arsenal.opened.has(spot.id) and spot.overlaps_body(body):
			return spot
	return null


func at_stall(body: Node3D) -> bool:
	return stall != null and stall.overlaps_body(body)


## Name of what the prompt offers.
static func prompt_key(spot: WeaponSpot) -> String:
	return "UI.HUD.OPEN_CHEST" if spot.is_chest else "UI.HUD.TAKE_KEEPSAKE"


## Gives Wren what `spot` holds, once.
func take(spot: WeaponSpot, stores: Stores) -> bool:
	if not _arsenal.open(spot.id):
		return false
	spot.on_taken()
	UiSounds.play(self, "ui_confirm")
	if spot.coins > 0:
		stores.add_coins(spot.coins)
		Events.margin_note_requested.emit(tr("UI.ARMS.COINS").format({"count": spot.coins}))
	for id: StringName in [spot.weapon_id, spot.also_id]:
		if id != &"" and _arsenal.add(id):
			var weapon := WeaponFindsData.weapon(id)
			Events.margin_note_requested.emit(
				tr("UI.ARMS.FOUND").format({"name": tr(weapon.display_name)})
			)
	return true


func _add(spot: WeaponSpot, row: Dictionary) -> void:
	spot.position = _place(row)
	add_child(spot)
	spots.append(spot)
	if _arsenal.opened.has(spot.id):
		spot.on_taken(true)


func _place(row: Dictionary) -> Vector3:
	var x := float(row["x"])
	var z := float(row["z"])
	return Vector3(x, maxf(_ground.call(x, z), _water_level), z)


func _own_bodies() -> Array[RID]:
	var out: Array[RID] = []
	for body: StaticBody3D in find_children("*", "StaticBody3D", true, false):
		out.append(body.get_rid())
	return out
