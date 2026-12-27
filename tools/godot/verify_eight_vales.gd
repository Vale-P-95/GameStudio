## Checks the lowest of the Eight Vales: the heights of the POIs match the terrain, every kind of
## object is known, water and falls are at their levels, the rest points advance the light, the
## player stands on the terrain and a capsule of its size walks every path both ways (ford, stairs,
## red bridge and village street included). Exits with code 1 on any problem.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/verify_eight_vales.tscn \
##   [-- path,path...]
extends Node

const LevelWalker := preload("res://tools/godot/level_walker.gd")

const POI_HEIGHT_TOLERANCE := 0.6
const REST_POINTS := 2
## Crevices between the gorge walls and the steep ground where Wren hung for good.
const CREVICES: Array[Vector3] = [Vector3(-23.0, 56.0, 127.0), Vector3(-29.68, 112.13, -71.7)]


func _ready() -> void:
	var world: EightValesWorld = (
		load("res://src/levels/eight_vales/eight_vales_world.tscn").instantiate()
	)
	add_child(world)
	await get_tree().process_frame
	get_tree().paused = false
	var problems := PackedStringArray()
	problems.append_array(world.layout.validate())
	for entry: Dictionary in world.layout.pois():
		var ground := world.height_at(float(entry["x"]), float(entry["z"]))
		if absf(ground - float(entry["y"])) > POI_HEIGHT_TOLERANCE:
			problems.append("%s: JSON y %.2f, terrain %.2f" % [entry["id"], entry["y"], ground])
	_check_water(world, problems)
	if get_tree().get_nodes_in_group("rest_point").size() != REST_POINTS:
		problems.append("expected %d rest points" % REST_POINTS)
	var before := world.current_preset
	var after := world.rest("V03")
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
	await _check_crevices(world, problems)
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
	print("verify_eight_vales: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


func _check_water(world: EightValesWorld, problems: PackedStringArray) -> void:
	var pool: Dictionary = world.layout.data["pool"]
	var x := float(pool["c"][0])
	var z := float(pool["c"][1])
	if not is_equal_approx(world.water_surface_at(x, z), float(pool["y"])):
		problems.append("no water in the middle of the pool")
	if is_finite(world.water_surface_at(x, z - 60.0)):
		problems.append("water outside of the pool")
	for spec: Dictionary in world.layout.data["falls"]:
		var top := world.height_at(float(spec["x"]), float(spec["z"]) - 1.5)
		if absf(top - float(spec["top"])) > 1.0:
			problems.append("fall at z %.0f: lip %.1f, bed %.1f" % [spec["z"], spec["top"], top])


## Dropped into a crevice, Wren is back on a floor within a few seconds.
func _check_crevices(world: EightValesWorld, problems: PackedStringArray) -> void:
	var hero: Player = world.player
	hero.read_device_input = false
	for crevice in CREVICES:
		hero.global_position = crevice
		hero.velocity = Vector3.ZERO
		for i in 300:
			await get_tree().physics_frame
		var out: bool = hero.is_on_floor() and hero.global_position.distance_to(crevice) > 3.0
		print("crevice %s: left at %s" % [crevice, hero.global_position])
		if not out:
			problems.append("wedged in the crevice at %s" % crevice)


## One collider without a finite place breaks the search of the physics engine for everybody.
func _check_colliders(world: EightValesWorld, problems: PackedStringArray) -> void:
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
