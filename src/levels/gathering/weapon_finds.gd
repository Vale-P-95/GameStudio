## The land weapons in a level (design/mechanics/armi-oggetti-valuta.md §15): the ones left in
## the world, the long chests and the stall. Built by FieldInteraction from weapon_finds.json.
## With them the bundles, the baskets and the hidden cache of <land>_containers.json
## (design/mechanics/scrigni-e-ricompense.md): coins, materials or a weapon inside, opened once.
## A row with "y" hangs or floats at that height; the others stand on what is under them.
class_name WeaponFinds
extends Node3D

## Ray from this far above the terrain, to land on decks and docks.
const RAY_UP := 4.0
const WORLD_LAYER := 1
## Free of tall grass around a find or a chest, so that it shows from the path (m).
const CLEAR := 2.6
## Share of the radius of a pit that is flat bed.
const PIT_FLOOR := 0.35
## Half the width of a hollow in dry ground: with one height for each metre, the four around its
## middle go down and the sod of the model hides the slopes.
const HOLLOW_HALF := 1.0
## Seconds the goods show in the open container before they are gone.
const PUT_AWAY := 1.6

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
	for row: Dictionary in entry.get("finds", []):
		_add(WeaponSpot.create(row, false, player_layer), row)
	for row: Dictionary in entry.get("chests", []):
		_add(WeaponSpot.create(row, true, player_layer), row)
	for row: Dictionary in WeaponFindsData.containers(land_id):
		_add(WeaponSpot.create(row, true, player_layer), row)
	if not entry.has("shop"):
		return
	stall = WeaponStall.create(land_id, entry["shop"], player_layer)
	stall.position = _place(entry["shop"])
	add_child(stall)


## Every place it takes up, as (x, z, radius), to keep the tall grass away.
static func clearings(land_id: String) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var entry := WeaponFindsData.land(land_id)
	var rows: Array = entry.get("finds", []) + entry.get("chests", [])
	for row: Dictionary in rows + WeaponFindsData.containers(land_id):
		out.append(Vector3(float(row["x"]), float(row["z"]), CLEAR))
	if entry.has("shop"):
		out.append(Vector3(float(entry["shop"]["x"]), float(entry["shop"]["z"]), 3.6))
	return out


## The same places as rows [x, z, radius] in the "trodden" list of a layout, free of plants.
## The containers came after the forest: noted as later, they only take away the plants they
## stand on, without moving all the others (see ScatterHistory).
static func tread(layout: Dictionary, land_id: String) -> void:
	var rows := clearings(land_id).map(func(at: Vector3) -> Array: return [at.x, at.y, at.z])
	var later: Array = WeaponFindsData.containers(land_id).map(
		func(row: Dictionary) -> Array:
			var at := Vector3(float(row["x"]), float(row["z"]), CLEAR)
			return [at.x, at.y, at.z]
	)
	layout["trodden"] = layout.get("trodden", []) + rows
	if later.is_empty():
		return
	var base: Dictionary = layout.get("scatter_base", {}).duplicate()
	base["trodden_later"] = base.get("trodden_later", []) + later
	layout["scatter_base"] = base


## Digs the hollows a cache needs under the water ("pit": radius and bed under the water, in
## metres), before the terrain takes `heights` (one float for each metre, centred on the origin).
## In dry ground "hollow" does it: radius to level at the "y" of the cache, and depth.
static func dig(heights: Image, land_id: String, water_level: float) -> void:
	var half := heights.get_size() / 2
	for row: Dictionary in WeaponFindsData.containers(land_id):
		if row.has("hollow"):
			_hollow(heights, row)
		if not row.has("pit"):
			continue
		var middle := Vector2(float(row["x"]), float(row["z"]))
		var radius := float(row["pit"][0])
		var bed := water_level - float(row["pit"][1])
		var reach := ceili(radius)
		for z in range(floori(middle.y) - reach, ceili(middle.y) + reach + 1):
			for x in range(floori(middle.x) - reach, ceili(middle.x) + reach + 1):
				var away := middle.distance_to(Vector2(x, z)) / radius
				var at := Vector2i(x, z) + half
				if away >= 1.0 or not Rect2i(Vector2i.ZERO, heights.get_size()).has_point(at):
					continue
				var was := heights.get_pixelv(at).r
				var now := lerpf(bed, was, smoothstep(PIT_FLOOR, 1.0, away))
				heights.set_pixelv(at, Color(minf(was, now), 0.0, 0.0))


static func _hollow(heights: Image, row: Dictionary) -> void:
	var middle := Vector2(float(row["x"]), float(row["z"]))
	var radius := float(row["hollow"][0])
	var level := float(row["y"])
	var half := heights.get_size() / 2
	for z in range(ceili(middle.y - radius), floori(middle.y + radius) + 1):
		for x in range(ceili(middle.x - radius), floori(middle.x + radius) + 1):
			var away := (Vector2(x, z) - middle).abs()
			if away.length() > radius:
				continue
			var inside := maxf(away.x, away.y) < HOLLOW_HALF
			var now := level - (float(row["hollow"][1]) if inside else 0.0)
			heights.set_pixelv(Vector2i(x, z) + half, Color(now, 0.0, 0.0))


## Stands everything on what is really under it, once the land's bodies exist.
func settle() -> void:
	for spot in spots:
		if spot.fixed_height:
			continue
		spot.global_position.y = ground_under(spot.global_position)
	if stall == null:
		return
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


## Gives Wren what `spot` holds, once. The words come when the lid is up and it shows.
func take(spot: WeaponSpot, stores: Stores, catalog: ItemCatalog = null) -> bool:
	if not _arsenal.open(spot.id):
		return false
	spot.on_taken()
	UiSounds.play(self, "ui_confirm")
	var words: Array[String] = []
	if spot.coins > 0:
		stores.add_coins(spot.coins)
		words.append(tr("UI.ARMS.COINS").format({"count": spot.coins}))
	for id in spot.items:
		stores.add_material(id, spot.items[id])
		var item := catalog.get_material(id) if catalog != null else null
		if item != null:
			var values := {"count": spot.items[id], "name": tr(item.display_name)}
			words.append(tr("UI.HUD.GATHERED").format(values))
	for id: StringName in [spot.weapon_id, spot.also_id]:
		if id != &"" and _arsenal.add(id):
			var weapon := WeaponFindsData.weapon(id)
			words.append(tr("UI.ARMS.FOUND").format({"name": tr(weapon.display_name)}))
	_tell(words, spot)
	return true


## Says what was inside when it shows, then Wren puts it away.
func _tell(words: Array[String], spot: WeaponSpot) -> void:
	if spot.reveal_time() > 0.0 and is_inside_tree():
		await get_tree().create_timer(spot.reveal_time()).timeout
	for line in words:
		Events.margin_note_requested.emit(line)
	if spot.reveal_time() > 0.0 and is_inside_tree():
		await get_tree().create_timer(PUT_AWAY).timeout
		if is_instance_valid(spot):
			spot.clear_out()


func _add(spot: WeaponSpot, row: Dictionary) -> void:
	spot.position = _place(row)
	add_child(spot)
	spots.append(spot)
	if _arsenal.opened.has(spot.id):
		spot.on_taken(true)


func _place(row: Dictionary) -> Vector3:
	var x := float(row["x"])
	var z := float(row["z"])
	if row.has("y"):
		return Vector3(x, float(row["y"]), z)
	return Vector3(x, maxf(_ground.call(x, z), _water_level), z)


func _own_bodies() -> Array[RID]:
	var out: Array[RID] = []
	for body: StaticBody3D in find_children("*", "StaticBody3D", true, false):
		out.append(body.get_rid())
	return out
