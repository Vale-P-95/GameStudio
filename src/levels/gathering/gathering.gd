## The gathering points of a land, read from JSON (id, item, count, x, z). The
## height always comes from the terrain, so the points follow it when the
## levels change. Taken points grow back at a rest; picking goes straight into
## the Stores.
class_name Gathering
extends Node3D

var points: Array[GatherPoint] = []


## Builds the points of `path`. `ground` returns the height at (x, z).
func build(path: String, ground: Callable, water_level: float, player_layer: int) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for row: Dictionary in data.get("points", []):
		var point := GatherPoint.create(StringName(row["item"]), int(row["count"]), player_layer)
		point.name = row["id"]
		var x := float(row["x"])
		var z := float(row["z"])
		point.position = Vector3(x, maxf(ground.call(x, z), water_level), z)
		add_child(point)
		points.append(point)


## The point `body` can pick from now, or null.
func in_reach(body: Node3D) -> GatherPoint:
	for point in points:
		if not point.taken and point.overlaps_body(body):
			return point
	return null


## Display name of what a point gives.
static func item_name(point: GatherPoint, catalog: ItemCatalog) -> String:
	var material := catalog.get_material(point.item_id)
	if material != null:
		return material.display_name
	var consumable := catalog.get_consumable(point.item_id)
	return consumable.display_name if consumable != null else String(point.item_id)


## Puts the point's yield in the stores. False if it was already taken.
func collect(point: GatherPoint, stores: Stores, catalog: ItemCatalog) -> bool:
	if point.taken:
		return false
	var consumable := catalog.get_consumable(point.item_id)
	if consumable != null:
		stores.add_consumable(consumable, point.count)
	else:
		stores.add_material(point.item_id, point.count)
	point.set_taken(true)
	return true


func regrow() -> void:
	for point in points:
		point.set_taken(false)
