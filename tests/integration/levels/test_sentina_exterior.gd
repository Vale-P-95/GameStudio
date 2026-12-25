## The harbour and the yard of Wyrmcrest (plates 329 and 330) can be walked: a body as wide as Wren
## follows every route on the unseen boxes of the layout, without the models.
extends GdUnitTestSuite

const DATA := "res://src/levels/sentina/data/"
const FILES: Array[String] = [
	"sentina_exterior.json", "exterior/marsh.json", "exterior/porto.json", "exterior/cortile.json"
]
const ROUTES := "res://tests/integration/levels/sentina_exterior_routes.json"
const SPEED := 4.0
const FALL := 0.3
const NEAR := 0.25
const STEPS := 900

var _walker: CharacterBody3D


func before_test() -> void:
	var world: Node3D = auto_free(Node3D.new())
	add_child(world)
	for file in FILES:
		var zone: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA + file))
		for box: Array in zone.get("solids", []):
			world.add_child(_solid(box))
	_walker = CharacterBody3D.new()
	_walker.floor_snap_length = 0.4
	var shape := CollisionShape3D.new()
	var body := CapsuleShape3D.new()
	body.radius = 0.35
	body.height = 1.7
	shape.shape = body
	shape.position.y = 0.85
	_walker.add_child(shape)
	world.add_child(_walker)


func test_every_route_reaches_its_end() -> void:
	var routes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	assert_int(routes.size()).is_equal(8)
	for route: String in routes:
		var points: Array = routes[route]
		_walker.global_position = _at(points[0]) + Vector3.UP * 0.1
		_walker.velocity = Vector3.ZERO
		await get_tree().physics_frame
		for i in range(1, points.size()):
			var goal := _at(points[i])
			await _walk_to(goal)
			var off := _walker.global_position - goal
			var there := Vector2(off.x, off.z).length() < NEAR and absf(off.y) < 0.5
			(
				assert_bool(there)
				. override_failure_message(
					"%s: stopped at %s on the way to %s" % [route, _walker.global_position, goal]
				)
				. is_true()
			)


func _walk_to(goal: Vector3) -> void:
	for step in STEPS:
		var way := goal - _walker.global_position
		way.y = 0.0
		if way.length() < NEAR:
			return
		var fall := 0.0 if _walker.is_on_floor() else _walker.velocity.y - FALL
		_walker.velocity = way.normalized() * SPEED + Vector3.UP * fall
		_walker.move_and_slide()
		await get_tree().physics_frame


func _solid(box: Array) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = Vector3(box[0], box[1], box[2])
	body.rotation_degrees = Vector3(box[7], box[6], 0.0)
	var shape := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(box[3], box[4], box[5])
	shape.shape = slab
	body.add_child(shape)
	return body


func _at(point: Array) -> Vector3:
	return Vector3(point[0], point[1], point[2])
