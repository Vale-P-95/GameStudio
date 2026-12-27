## Checks the coast of the Floe: the heights of the POIs match the terrain, every POI is dry, the
## cold sea brings the hero back to the ice, the rest points advance the light, the player stands
## on the terrain and a capsule of its size walks every path both ways (stairs, ramps and cave
## included). Exits with code 1 on any problem.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/verify_floe.tscn \
##   [-- path,path...]
extends Node

const LevelWalker := preload("res://tools/godot/level_walker.gd")

const POI_HEIGHT_TOLERANCE := 0.6
const REST_POINTS := 3
const COLD_FRAMES := 150


func _ready() -> void:
	var world: FloeWorld = load("res://src/levels/floe/floe_world.tscn").instantiate()
	add_child(world)
	await get_tree().process_frame
	get_tree().paused = false
	var problems := PackedStringArray()
	problems.append_array(world.layout.validate())
	for entry: Dictionary in world.layout.pois():
		var ground := world.height_at(float(entry["x"]), float(entry["z"]))
		if absf(ground - float(entry["y"])) > POI_HEIGHT_TOLERANCE:
			problems.append("%s: JSON y %.2f, terrain %.2f" % [entry["id"], entry["y"], ground])
	if get_tree().get_nodes_in_group("rest_point").size() != REST_POINTS:
		problems.append("expected %d rest points" % REST_POINTS)
	var before := world.current_preset
	var after := world.rest("I04")
	if after == "" or after == before:
		problems.append("rest did not advance the light")
	for i in 90:
		await get_tree().physics_frame
	var at := world.player.global_position
	var drift := absf(at.y - world.height_at(at.x, at.z))
	print("player rests %.2f m from the terrain at the spawn" % drift)
	if drift > 0.3:
		problems.append("player does not stand on the terrain (%.2f m off)" % drift)
	await _check_sea(world, problems)
	await _check_crevasse(world, problems)
	_check_colliders(world, problems)
	# The ground follows the walker from here on: the hero waits.
	world.player.process_mode = Node.PROCESS_MODE_DISABLED
	var walker: LevelWalker = LevelWalker.new(world)
	world.add_child(walker)
	world.terrain.collision_target = walker
	var args := OS.get_cmdline_user_args()
	var paths: Array = world.layout.paths().keys()
	if args.size() > 0:
		paths = Array(args[0].split(","))
	for path: String in paths:
		var stuck: PackedStringArray = await walker.walk(path)
		print("walked %s: %s" % [path, "OK" if stuck.is_empty() else "%d stops" % stuck.size()])
		problems.append_array(stuck)
	for problem in problems:
		printerr("PROBLEM: ", problem)
	print("verify_floe: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


## The sea is deep off the coast and gives the hero back to the ice, the shelf is dry.
func _check_sea(world: FloeWorld, problems: PackedStringArray) -> void:
	var level := world.layout.water_level()
	if world.height_at(-120.0, 20.0) > level - FloeWorld.COLD_DEPTH:
		problems.append("the sea is not deep at -120, 20")
	var dry := world.player.global_position
	world.player.global_position = Vector3(-70.0, level - 1.2, 20.0)
	for i in COLD_FRAMES:
		await get_tree().physics_frame
	if world.player.global_position.distance_to(dry) > 1.0:
		problems.append("the cold sea does not bring the hero back")
	for entry: Dictionary in world.layout.pois():
		if float(entry["y"]) < level + 0.8:
			problems.append("%s is not on the ice (%.2f m)" % [entry["id"], entry["y"]])


## Whoever falls into the tide crack, in the middle or near a narrow end, comes back to the ice.
func _check_crevasse(world: FloeWorld, problems: PackedStringArray) -> void:
	var level := world.layout.water_level()
	var dry := world.player.global_position
	for crack: Array in world.layout.data["lines"]["crevasse"]:
		var first := Vector2(float(crack[0][0]), float(crack[0][1]))
		var second := Vector2(float(crack[1][0]), float(crack[1][1]))
		for share: float in [0.4, 0.7, 1.0]:
			var over := first.lerp(second, share)
			world.player.global_position = Vector3(over.x, level - 1.2, over.y)
			for i in COLD_FRAMES:
				await get_tree().physics_frame
			var off := world.player.global_position.distance_to(dry)
			if off > 1.0:
				problems.append("the crack at %.0f, %.0f keeps the hero" % [over.x, over.y])
			world.player.global_position = dry
			for i in 10:
				await get_tree().physics_frame


## One collider without a finite place breaks the search of the physics engine for everybody.
func _check_colliders(world: FloeWorld, problems: PackedStringArray) -> void:
	for node in world.find_children("*", "CollisionShape3D", true, false):
		var part := node as CollisionShape3D
		if not part.global_transform.is_finite():
			problems.append("collider without a place: %s" % world.get_path_to(part))
		var hull := part.shape as ConvexPolygonShape3D
		if hull != null:
			for point in hull.points:
				if not point.is_finite():
					problems.append("broken hull: %s" % world.get_path_to(part))
					break
