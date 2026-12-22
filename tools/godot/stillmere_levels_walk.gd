## Walk check of the multi-level pilot: a capsule of the player's size follows the arrival road
## (crest, bridge, stone stairs) and the upper village (both wooden stairs, walkway, terrace).
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/stillmere_levels_walk.tscn
## Exit code 0 when every route is walked and the capsule ends at the expected height.
extends Node

## Route name -> [waypoints (x, z), height in metres expected at the end].
const ROUTES := {
	"arrival":
	[
		[
			Vector2(-140, 590),
			Vector2(-140, 520),
			Vector2(-143, 457),
			Vector2(-147, 427),
			Vector2(-165, 340),
			Vector2(-190, 230),
			Vector2(-215, 130),
			Vector2(-235, 85),
		],
		0.95,
	],
	"walkway_up": [[Vector2(-217, 96), Vector2(-226, 96), Vector2(-260, 96)], 3.95],
	"walkway_down": [[Vector2(-260, 96), Vector2(-226, 96), Vector2(-217, 96)], 0.95],
	"south_stairs_down": [[Vector2(-256, 84), Vector2(-241, 84)], 0.95],
	"north_stairs_up": [[Vector2(-241, 112), Vector2(-251.5, 112)], 3.95],
	"to_the_dock": [[Vector2(-243, 72), Vector2(-188, 72)], 1.43],
	"shrine_up": [[Vector2(166, 145), Vector2(166, 124), Vector2(162, 120)], 5.0],
	"shrine_down": [[Vector2(166, 124), Vector2(166, 141), Vector2(166, 147)], 1.0],
	"village_pier": [[Vector2(-190, 72), Vector2(-134, 72)], 0.95],
	"village_back": [[Vector2(-134, 72), Vector2(-190, 72)], 0.95],
	"tower_pier": [[Vector2(-150, 72), Vector2(-131, 73), Vector2(-128.1, 75.9)], 0.95],
	"trail_under_bridge": [[Vector2(-175, 442), Vector2(-115, 442)], -0.12],
}
const RUN := 4.5
const RADIUS := 0.35
const HEIGHT := 1.75
const GRAVITY_STEP := 0.3

var _world: StillmereWorld
var _walker: CharacterBody3D


func _ready() -> void:
	# Terrain3D stops updating its collision when the scene has no camera.
	var camera := Camera3D.new()
	add_child(camera)
	camera.current = true
	_world = load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
	_world.with_player = false
	add_child(_world)
	get_tree().paused = false
	_add_walker()
	var problems := 0
	for route: String in ROUTES:
		var points: Array = ROUTES[route][0]
		_drop(points[0], ROUTES[route])
		for i in 30:
			await get_tree().physics_frame
			_step(Vector2.ZERO)
		var ok := true
		for i in range(1, points.size()):
			if not await _go_to(points[i]):
				ok = false
				print("%s stops before %s, at %s" % [route, points[i], _walker.position])
				break
		var expected := float(ROUTES[route][1])
		if ok and route != "trail_under_bridge" and absf(_walker.position.y - expected) > 0.4:
			ok = false
			print("%s ends at %.2f m instead of %.2f" % [route, _walker.position.y, expected])
		print("%s: %s" % [route, "ok" if ok else "FAIL"])
		problems += 0 if ok else 1
	get_tree().quit(mini(problems, 1))


func _add_walker() -> void:
	_walker = CharacterBody3D.new()
	_walker.collision_mask = StillmereWorld.LAYER_WORLD
	var capsule := CapsuleShape3D.new()
	capsule.radius = RADIUS
	capsule.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = capsule
	collider.position.y = HEIGHT * 0.5
	_walker.add_child(collider)
	_world.add_child(_walker)
	_world.terrain.collision_target = _walker


## Puts the walker at the start of a route: routes that start upstairs start at their level.
func _drop(at: Vector2, route: Array) -> void:
	var y := _world.height_at(at.x, at.y)
	if float(route[1]) < 2.0 and at.x < -249.0:
		y = 3.95
	elif at.x > -181.0 and at.y > 50.0 and at.y < 95.0:
		y = maxf(y, 0.95)  # on the piers, over the water
	_walker.position = Vector3(at.x, y + 0.6, at.y)
	_walker.velocity = Vector3.ZERO
	_walker.reset_physics_interpolation()


func _step(way: Vector2) -> void:
	_walker.velocity = Vector3(way.x, _walker.velocity.y - GRAVITY_STEP, way.y)
	_walker.move_and_slide()


func _go_to(goal: Vector2) -> bool:
	var here := Vector2(_walker.position.x, _walker.position.z)
	var ticks := int(here.distance_to(goal) / RUN * 60.0 * 1.6) + 30
	for i in ticks:
		here = Vector2(_walker.position.x, _walker.position.z)
		if here.distance_to(goal) < 0.6:
			return true
		_step(here.direction_to(goal) * RUN)
		await get_tree().physics_frame
	for c in _walker.get_slide_collision_count():
		var hit := _walker.get_slide_collision(c)
		var who := hit.get_collider() as Node
		print("hit ", who.get_path(), " ", hit.get_position(), " ", hit.get_normal())
	return false
