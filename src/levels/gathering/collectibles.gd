## The collectibles of a land: builds the ones not yet in the notebook and
## writes them there. Outdoors the height comes from the floor or deck under
## each place; a row with "room" and "pos" lies in that interior, and appears
## whenever the room is built.
class_name Collectibles
extends Node3D

## Ray from this far above the terrain, to land on decks and docks.
const RAY_UP := 4.0
const WORLD_LAYER := 1
const PUT_AWAY := WeaponFinds.PUT_AWAY

var spots: Array[CollectibleSpot] = []
var land: String
var _player_layer: int
var _collection: Collection
var _ground: Callable
var _water_level: float


func build(
	land_id: String, collection: Collection, ground: Callable, water_level: float, player_layer: int
) -> void:
	land = land_id
	_collection = collection
	_ground = ground
	_water_level = water_level
	_player_layer = player_layer
	for row: Dictionary in collection.rows(land_id):
		if row.has("room"):
			continue
		var spot := CollectibleSpot.create(row, player_layer)
		var x := float(row["x"])
		var z := float(row["z"])
		spot.position = Vector3(x, maxf(ground.call(x, z), water_level), z)
		add_child(spot)
		spots.append(spot)
		if collection.has(spot.id):
			spot.on_found(true)


func _ready() -> void:
	get_tree().node_added.connect(_on_node_added)


## Lays the collectibles of `room` in it, at their place in the room's space.
func furnish(room: Node3D, room_id: StringName) -> void:
	for row: Dictionary in _collection.rows(land):
		if StringName(row.get("room", "")) != room_id:
			continue
		var had := _collection.has(StringName(row["id"]))
		# An open container stays in its room.
		if had and not row.has("container"):
			continue
		var spot := CollectibleSpot.create(row, _player_layer)
		var at: Array = row["pos"]
		spot.position = Vector3(at[0], at[1], at[2])
		room.add_child(spot)
		spots.append(spot)
		if had:
			spot.on_found(true)


func _on_node_added(node: Node) -> void:
	var room := node as InteriorRoom
	if room != null and room.room_id != &"":
		furnish.call_deferred(room, room.room_id)


## Stands every spot on what is really under it, once the land's bodies exist.
func settle() -> void:
	var space := get_world_3d().direct_space_state
	for spot in spots:
		if spot.get_parent() != self:
			continue
		var from := spot.global_position + Vector3.UP * RAY_UP
		var query := PhysicsRayQueryParameters3D.create(
			from, from + Vector3.DOWN * (RAY_UP * 2.0), WORLD_LAYER
		)
		var hit := space.intersect_ray(query)
		if not hit.is_empty():
			spot.global_position.y = maxf(hit.position.y, _water_level)


## The collectible `body` stands by, or null.
func in_reach(body: Node3D) -> CollectibleSpot:
	# Spots of a room go away with it.
	spots = spots.filter(func(s: Variant) -> bool: return is_instance_valid(s))
	for spot in spots:
		if not _collection.has(spot.id) and spot.overlaps_body(body):
			return spot
	return null


## Writes `spot` in the notebook; a finished set of tales or sketches is worth
## a skill point. False if it was already there.
func collect(spot: CollectibleSpot, skills: SkillTree) -> bool:
	if not _collection.add(spot.id):
		return false
	spot.on_found()
	UiSounds.play(self, "ui_confirm")
	var words: Array[String] = [
		tr("UI.COLL.FOUND").format({"name": tr(Collection.key(spot.id, "NAME"))})
	]
	if _collection.is_complete(land, spot.family):
		var family := tr("UI.COLL.FAMILY.%s" % String(spot.family).to_upper())
		words.append(tr("UI.COLL.FAMILY_DONE").format({"name": family}))
		if Collection.POINT_FAMILIES.has(spot.family):
			skills.earn(StringName("set_%s_%s" % [land, spot.family]))
	_tell(words, spot)
	return true


## Says what was inside when it shows, then Wren puts it away.
func _tell(words: Array[String], spot: CollectibleSpot) -> void:
	if spot.reveal_time() > 0.0 and is_inside_tree():
		await get_tree().create_timer(spot.reveal_time()).timeout
	for line in words:
		Events.margin_note_requested.emit(line)
	if spot.reveal_time() > 0.0 and is_inside_tree():
		await get_tree().create_timer(PUT_AWAY).timeout
		if is_instance_valid(spot):
			spot.clear_out()
