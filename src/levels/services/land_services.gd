## The places of a land that do something for Wren, read from `<land>_services.json`: signs on the
## map, lookouts, machines, rests, counters that trade or make, fishing holes, spilt wax
## (design/mechanics/luoghi-con-funzione.md). Heights come from the ground unless a row has `y`.
class_name LandServices
extends Node3D

var _ground: Callable
var _catalog := ItemCatalog.new()


## Builds the services of `path` under a new node. `ground` answers the height at (x, z).
static func create(path: String, ground: Callable) -> LandServices:
	var services := LandServices.new()
	services.name = "Services"
	services._ground = ground
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for row: Dictionary in data.get("marks", []):
		services._place(services._mark(row), row)
	for row: Dictionary in data.get("lookouts", []):
		services._place(services._lookout(row), row, float(row["above"]))
	for row: Dictionary in data.get("machines", []):
		services._place(Machine.create(row["kind"], row["key"]), row)
	for row: Dictionary in data.get("counters", []):
		services._place(services._counter(row), row, 1.0)
	for row: Dictionary in data.get("rests", []):
		services._place(services._rest(row), row, 1.0)
	for row: Dictionary in data.get("fishing", []):
		services._place(FishingHole.create(row), row)
	for row: Dictionary in data.get("hot_wax", []):
		services._place(HotWax.create(float(row["size"]), float(row["damage"])), row, 0.03)
	return services


func _place(node: Node3D, row: Dictionary, above := 0.0) -> void:
	var x := float(row["x"])
	var z := float(row["z"])
	var y := float(row["y"]) if row.has("y") else float(_ground.call(x, z))
	node.position = Vector3(x, y + above, z)
	node.rotation.y = deg_to_rad(float(row.get("yaw", 0.0)))
	if row.has("id"):
		node.name = String(row["id"])
	add_child(node)


func _mark(row: Dictionary) -> MapLandmark:
	var mark := MapLandmark.new()
	mark.id = StringName(row["id"])
	mark.kind = MapLandmark.Kind[row["kind"]]
	mark.notice_radius = float(row["notice"])
	mark.label_key = row["label"]
	return mark


func _lookout(row: Dictionary) -> Lookout:
	var lookout := Lookout.new()
	lookout.reach = float(row["reach"])
	lookout.line = row["note"]
	for id: String in row["shows"]:
		lookout.shows.append(StringName(id))
	return lookout


## A place to rest and read, like the POIs of kind "rest" of the layouts.
func _rest(row: Dictionary) -> Area3D:
	var area := Area3D.new()
	area.add_to_group(&"rest_point")
	area.collision_layer = 0
	area.collision_mask = Station.LAYER_PLAYER_BODY
	area.set_meta(&"poi_id", row["id"])
	var shape := SphereShape3D.new()
	shape.radius = float(row["radius"])
	var collider := CollisionShape3D.new()
	collider.shape = shape
	area.add_child(collider)
	return area


func _counter(row: Dictionary) -> Station:
	var station := Station.create(tr(row["prompt"]), float(row["radius"]))
	station.used.connect(func(_player: Node3D) -> void: open(row))
	return station


## Opens the page of a counter.
func open(row: Dictionary) -> ServicePanel:
	var panel := ServicePanel.new()
	panel.setup(row, GameSession.stores, _catalog)
	add_child(panel)
	panel.closed.connect(GameSession.save_game)
	return panel
