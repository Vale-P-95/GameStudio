## Walk check of the Hollow Plains blockout: a capsule of the player's size stands on five key
## spots and walks through the open door of every building. Runs headless in about a minute.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/hollow_plains_walk.tscn
## Exit code 0 when every spot holds and every building can be entered.
extends Node

const SPOTS := [
	Vector2(0, 600), Vector2(-60, 300), Vector2(207, -18), Vector2(480, -250), Vector2(-430, -372)
]
## Door position along the front wall, by building (HollowPlainsShapes).
const DOORS := {"house_a": -0.9, "house_b": 1.0, "council_hall": 0.0, "hut": 1.0, "granary": 0.0}
const RADIUS := 0.35
const HEIGHT := 1.75
const PACE := 4.0
const GRAVITY_STEP := 0.3

var _world: HollowPlainsWorld
var _walker: CharacterBody3D


func _ready() -> void:
	# Terrain3D stops updating its collision when the scene has no camera.
	var camera := Camera3D.new()
	add_child(camera)
	camera.current = true
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.with_player = false
	add_child(_world)
	get_tree().paused = false
	_add_walker()
	var problems := 0
	for spot: Vector2 in SPOTS:
		await _walk(Vector3(spot.x, 0.0, spot.y), Vector3.ZERO, 60)
		if not _walker.is_on_floor() or _above_ground() < -0.5:
			problems += 1
			print("spot %s does not hold: %.2f m" % [spot, _above_ground()])
	var entered := 0
	for item: Dictionary in _world.layout.data["objects"]:
		if not DOORS.has(item["k"]):
			continue
		if await _enters(item):
			entered += 1
		else:
			problems += 1
			print("blocked: %s at %s, %s" % [item["k"], item["x"], item["z"]])
	print("walk check: %d buildings entered, %d problems" % [entered, problems])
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


func _enters(item: Dictionary) -> bool:
	var turn := Basis(Vector3.UP, deg_to_rad(float(item["yaw"])))
	var at := Vector3(float(item["x"]), 0.0, float(item["z"]))
	var far := 8.5 if item["k"] == "council_hall" else 5.0
	var start := at + turn * Vector3(float(DOORS[item["k"]]), 0.0, far)
	await _walk(start, turn * Vector3(0.0, 0.0, -PACE), int((far + 0.5) / PACE * 60.0))
	var local := turn.inverse() * (_walker.position - at)
	return absf(local.z) < 1.6 and _above_ground() > -0.5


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
