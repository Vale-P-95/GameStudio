## Checks Scrivenhold: the heights of the POIs match the terrain, the rest point advances the
## light, the player stands on the terrain and a capsule of its size walks every path both ways
## (flights of the avenue, bridges, passages, outer stairs of the market). Exits with code 1 on
## any problem.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/verify_scrivenhold.tscn \
##   [-- path,path...]
extends Node

const LEVEL := "res://src/levels/scrivenhold/scrivenhold_world.tscn"
const LevelWalker := preload("res://tools/godot/level_walker.gd")

const POI_HEIGHT_TOLERANCE := 0.6
const REST_POINTS := 1


func _ready() -> void:
	var world: ScrivenholdWorld = load(LEVEL).instantiate()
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
	var after := world.rest("K06")
	if after == "" or after == before:
		problems.append("rest did not advance the light")
	for i in 90:
		await get_tree().physics_frame
	var at := world.player.global_position
	var drift := absf(at.y - world.height_at(at.x, at.z))
	print("player rests %.2f m from the terrain at the spawn" % drift)
	if drift > 0.3:
		problems.append("player does not stand on the terrain (%.2f m off)" % drift)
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
	print("verify_scrivenhold: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


## One collider without a finite place breaks the search of the physics engine for everybody.
func _check_colliders(world: ScrivenholdWorld, problems: PackedStringArray) -> void:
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
