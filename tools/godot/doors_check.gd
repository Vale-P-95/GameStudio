## Checks the doorsteps of the furnished houses of a land without opening the land: in front of
## every way in there must be a floor at the right height and room for Wren. It builds only the
## objects around the houses, so it takes less than a minute and needs no textures. A door it
## calls "alone" cannot be reached on foot from 6 m away: right for a balcony, wrong for a street
## door.
##
##   godot --headless --path . -s res://tools/godot/doors_check.gd -- narrows
extends SceneTree

const FloorFlood := preload("res://tools/godot/playtester/floor_flood.gd")

## Lands whose objects are placed by ObjectPlacer -> the catalogues they read, in order.
const LANDS := {
	"narrows": ["hollow_plains", "cedar_deep", "narrows"],
	"floe": ["cedar_deep", "floe"],
	"hollow_plains": ["hollow_plains"],
	"scrivenhold": ["hollow_plains", "cedar_deep", "scrivenhold"],
	"eight_vales": ["hollow_plains", "eight_vales"],
}
## Objects farther than this from every building are left out (m).
const NEAR := 14.0
## A step up or down that Wren takes without falling (m).
const STEP := 0.35
const BODY_RADIUS := 0.35
const BODY_HEIGHT := 1.8
## How the walk to a door is measured, as in the playtester: grid, step up, step down, distance (m).
const WALK_CELL := 0.2
const WALK_STEP := 0.35
const WALK_DROP := 0.5
const WALK := 6.0
## The ground has a layer of its own: the test of the doorstep looks at the objects only.
const GROUND_LAYER := 1 << 30

var _heights: Image


func _height_at(x: float, z: float) -> float:
	var n := _heights.get_width()
	var u := clampf(x + n / 2.0, 0, n - 1.001)
	var v := clampf(z + n / 2.0, 0, n - 1.001)
	var i := int(u)
	var j := int(v)
	var a := lerpf(_heights.get_pixel(i, j).r, _heights.get_pixel(i + 1, j).r, u - i)
	var b := lerpf(_heights.get_pixel(i, j + 1).r, _heights.get_pixel(i + 1, j + 1).r, u - i)
	return lerpf(a, b, v - j)


func _initialize() -> void:
	_check.call_deferred()


func _check() -> void:
	var land := OS.get_cmdline_user_args()[0]
	var dir := "res://src/levels/%s/data/%s" % [land, land]
	var layout := StillmereLayout.load_file(dir + "_layout.json")
	var span := layout.height_range()
	var raw := FileAccess.get_file_as_bytes(dir + "_height.r16")
	var n := int(sqrt(raw.size() / 2.0))
	_heights = Image.create(n, n, false, Image.FORMAT_RF)
	for j in n:
		for i in n:
			var k := 2 * (j * n + i)
			_heights.set_pixel(
				i, j, Color(lerpf(span.x, span.y, raw.decode_u16(k) / 65535.0), 0, 0)
			)
	print("LAND ", land, " ", n, " ", span)
	var kinds := {}
	for name: String in LANDS[land]:
		kinds.merge(
			ObjectPlacer.load_kinds("res://src/levels/%s/data/%s_objects.json" % [name, name]), true
		)
	if land == "hollow_plains":
		var zones := HollowPlainsZones.load_all()
		kinds = HollowPlainsZones.kinds_with(kinds, zones)
		for zone: Dictionary in zones.values():
			HollowPlainsZones.carve(_heights, zone.get("carve", []))
	var spots: Array[Vector2] = []
	for item: Dictionary in layout.data["objects"]:
		var info: Dictionary = kinds.get(item["k"], {})
		if info.get("building", false):
			spots.append(Vector2(item["x"], item["z"]))
	var near: Array = layout.data["objects"].filter(
		func(o: Dictionary) -> bool:
			return spots.any(
				func(s: Vector2) -> bool: return s.distance_to(Vector2(o["x"], o["z"])) < NEAR
			)
	)
	var objects := ObjectPlacer.new()
	root.add_child(objects)
	objects.build(near, kinds, _height_at)
	var houses: Array = objects.buildings()
	var table := dir + "_rooms.json"
	if FileAccess.file_exists(table):
		HouseRooms.furnish(objects, table)
	if layout.data.has("decks"):
		LevelDecks.build(objects, layout.data["decks"])
	_lay_ground()
	await physics_frame
	await physics_frame
	var space := objects.get_world_3d().direct_space_state
	var bad := 0
	var seen := 0
	var alone := 0
	for house: Node3D in houses:
		for door: Dictionary in house.get_meta(&"doors"):
			if not door.has("room"):
				continue
			seen += 1
			var spot := house.global_transform * InteriorVisits.doorstep(door).origin
			var ray := PhysicsRayQueryParameters3D.create(
				spot + Vector3.UP * 0.9, spot + Vector3.DOWN * 6, ~GROUND_LAYER
			)
			var hit := space.intersect_ray(ray)
			var ground := _height_at(spot.x, spot.z)
			var floor_y: float = maxf(ground, hit["position"].y if hit else -INF)
			var gap := spot.y - floor_y
			var body := CapsuleShape3D.new()
			body.radius = BODY_RADIUS
			body.height = 1.5
			var query := PhysicsShapeQueryParameters3D.new()
			query.shape = body
			query.collision_mask = ~GROUND_LAYER
			query.transform.origin = Vector3(spot.x, floor_y + 1.0, spot.z)
			var touch := space.intersect_shape(query, 4)
			var names := touch.map(
				func(t: Dictionary) -> String:
					return str(t["collider"].name) + "/" + str(t["collider"].get_parent().name)
			)
			var ok := absf(gap) < STEP and touch.is_empty()
			bad += 0 if ok else 1
			var line := "%s %s -> %s: step %.2f, floor %.2f, gap %.2f %s%s"
			var mark := "ok" if ok else "NO"
			var joined := _joined(space, Vector3(spot.x, floor_y, spot.z))
			alone += 0 if joined else 1
			var note := "" if joined else " alone"
			print(line % [mark, house.name, door["room"], spot.y, floor_y, gap, names, note])
	print("DOORS ", seen, " faults ", bad, " alone ", alone)
	quit()


## Gives the ground a body, so that the walk to a door can cross it.
func _lay_ground() -> void:
	var n := _heights.get_width()
	var shape := HeightMapShape3D.new()
	shape.map_width = n
	shape.map_depth = n
	shape.map_data = _heights.get_data().to_float32_array()
	var collider := CollisionShape3D.new()
	collider.shape = shape
	var ground := StaticBody3D.new()
	ground.position = Vector3(-0.5, 0.0, -0.5)
	ground.collision_layer = GROUND_LAYER
	ground.add_child(collider)
	root.add_child(ground)


## True when Wren can walk away from `from`, or from a place next to it.
func _joined(space: PhysicsDirectSpaceState3D, from: Vector3) -> bool:
	var area := Rect2(Vector2(from.x, from.z) - Vector2.ONE * WALK * 1.5, Vector2.ONE * WALK * 3.0)
	for near: Vector3 in [Vector3.ZERO, Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
		var flood := FloorFlood.new(space, 0xFFFFFFFF, [], BODY_RADIUS, BODY_HEIGHT)
		if flood.fill(from + near * 0.5, area, WALK_CELL, WALK_STEP, WALK_DROP, WALK):
			return true
	return false
