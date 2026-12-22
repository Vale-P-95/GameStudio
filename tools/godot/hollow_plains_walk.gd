## Walk check of the Hollow Plains: a capsule of the player's size stands on five key spots,
## follows the paths through the villages (stairs, arches, squares) and reaches every door at
## ground level. The creature boxes are removed first: some sit on the road on purpose.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/hollow_plains_walk.tscn
## Exit code 0 when every spot holds and every path and door is free.
extends Node

const SPOTS := [
	Vector2(0, 600), Vector2(-60, 300), Vector2(207, -18), Vector2(480, -250), Vector2(-430, -372)
]
## Paths walked where they cross the places of `gen_places.py`.
const ROUTES := ["entry_road", "empty_to_lived", "lived_to_pasture", "west_trail", "ruin_trail"]
const PLACES := [Vector2(-60, 300), Vector2(-300, 80), Vector2(-430, -380)]
const PLACE_REACH := 68.0
## Doors above this height open on a balcony or an upper floor (m).
const GROUND_FLOOR := 1.3
const DOOR_RUN := 3.2
const RUN := 5.0
const RADIUS := 0.35
const HEIGHT := 1.75
const GRAVITY_STEP := 0.3

var _world: HollowPlainsWorld
var _walker: CharacterBody3D
var _kinds: Dictionary = ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)


func _ready() -> void:
	# Terrain3D stops updating its collision when the scene has no camera.
	var camera := Camera3D.new()
	add_child(camera)
	camera.current = true
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.with_player = false
	add_child(_world)
	get_tree().paused = false
	for box in get_tree().get_nodes_in_group("creature_placeholder"):
		box.queue_free()
	_add_walker()
	var problems := 0
	for spot: Vector2 in SPOTS:
		await _walk(Vector3(spot.x, 0.0, spot.y), Vector3.ZERO, 60)
		if not _walker.is_on_floor() or _above_ground() < -0.5:
			problems += 1
			print("spot %s does not hold: %.2f m" % [spot, _above_ground()])
	for path: String in ROUTES:
		problems += await _follow(path)
	var reached := 0
	for item: Dictionary in _world.layout.data["objects"]:
		for door: Dictionary in _kinds[item["k"]].get("doors", []):
			if float(door["at"][1]) > GROUND_FLOOR or door.has("slope"):
				continue
			if await _reaches(item, door):
				reached += 1
			else:
				problems += 1
				print("blocked: %s, walker at %s" % [door["file"], _walker.position])
	print("walk check: %d doors reached, %d problems" % [reached, problems])
	get_tree().quit(mini(problems, 1))


func _add_walker() -> void:
	_walker = CharacterBody3D.new()
	_walker.collision_mask = ObjectPlacer.LAYER_WORLD
	var capsule := CapsuleShape3D.new()
	capsule.radius = RADIUS
	capsule.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = capsule
	collider.position.y = HEIGHT * 0.5
	_walker.add_child(collider)
	_world.add_child(_walker)
	_world.terrain.collision_target = _walker


## Walks the stretches of a path that cross a village, square, stairs and arches included.
func _follow(path: String) -> int:
	var points: Array = _world.layout.paths()[path]["pts"]
	var stuck := 0
	var walking := false
	for i in points.size() - 1:
		var goal := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
		if not PLACES.any(func(c: Vector2) -> bool: return c.distance_to(goal) < PLACE_REACH):
			walking = false
			continue
		if not walking:
			_drop(Vector2(float(points[i][0]), float(points[i][1])))
			walking = true
		if not await _go_to(goal):
			stuck += 1
			print("%s stops before %s, at %s" % [path, goal, _walker.position])
			_drop(goal)
	return stuck


func _go_to(goal: Vector2) -> bool:
	var here := Vector2(_walker.position.x, _walker.position.z)
	var ticks := int(here.distance_to(goal) / RUN * 60.0 * 1.6) + 20
	for i in ticks:
		here = Vector2(_walker.position.x, _walker.position.z)
		if here.distance_to(goal) < 0.6:
			return true
		var way := here.direction_to(goal) * RUN
		_walker.velocity = Vector3(way.x, _walker.velocity.y - GRAVITY_STEP, way.y)
		_walker.move_and_slide()
		await get_tree().physics_frame
	return false


## From a few steps in front of a door to the door itself.
func _reaches(item: Dictionary, door: Dictionary) -> bool:
	var scaled := Vector3.ONE * float(item.get("s", 1.0))
	var turn := Basis(Vector3.UP, deg_to_rad(float(item["yaw"]))).scaled(scaled)
	var ground := _world.height_at(float(item["x"]), float(item["z"]))
	var base := Vector3(float(item["x"]), ground, float(item["z"]))
	var leaf := Basis(Vector3.UP, deg_to_rad(float(door["yaw"])))
	var hinge := Vector3(float(door["at"][0]), float(door["at"][1]), float(door["at"][2]))
	var middle := base + turn * (hinge + leaf * Vector3(float(door["width"]) * 0.5, 0.0, 0.0))
	# the right leaf of a double door is mirrored: outside is always away from the building
	var outward := leaf * Vector3(0.0, 0.0, 1.0)
	if outward.dot(hinge) < 0.0:
		outward = -outward
	var out := (turn * outward).normalized()
	var goal := Vector2(middle.x, middle.z)
	for side: float in [0.0, 50.0, -50.0]:
		var start := middle + out.rotated(Vector3.UP, deg_to_rad(side)) * DOOR_RUN
		_drop(Vector2(start.x, start.z))
		await _go_to(goal)
		if Vector2(_walker.position.x, _walker.position.z).distance_to(goal) < 1.1:
			return true
	return false


func _drop(at: Vector2) -> void:
	_walker.position = Vector3(at.x, _world.height_at(at.x, at.y) + 0.6, at.y)
	_walker.velocity = Vector3.ZERO
	_walker.reset_physics_interpolation()


func _above_ground() -> float:
	return _walker.position.y - _world.height_at(_walker.position.x, _walker.position.z)


func _walk(from: Vector3, velocity: Vector3, ticks: int) -> void:
	_walker.position = Vector3(from.x, _world.height_at(from.x, from.z) + 0.4, from.z)
	_walker.velocity = Vector3.ZERO
	for i in 10:
		await get_tree().physics_frame
	for i in ticks:
		_walker.velocity = Vector3(velocity.x, _walker.velocity.y - GRAVITY_STEP, velocity.z)
		_walker.move_and_slide()
		await get_tree().physics_frame
