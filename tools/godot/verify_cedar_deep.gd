## Checks the Cedar Deep blockout: POI heights match the terrain, the critical path stays
## walkable, every scene has a trigger and a light preset, the four rest points advance the
## light, and the player stands on the terrain. Exits with code 1 on any problem.
##
## Usage: godot --headless --path . --script res://tools/godot/verify_cedar_deep.gd
extends SceneTree

const SAMPLE_STEP := 2.0
const MAX_SLOPE_DEGREES := 40.0
const POI_HEIGHT_TOLERANCE := 0.6


func _initialize() -> void:
	var world: CedarDeepWorld = (
		load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	)
	root.add_child(world)
	await process_frame
	var problems := PackedStringArray()
	problems.append_array(world.layout.validate())
	for entry: Dictionary in world.layout.pois():
		var ground := world.height_at(float(entry["x"]), float(entry["z"]))
		if absf(ground - float(entry["y"])) > POI_HEIGHT_TOLERANCE:
			problems.append("%s: JSON y %.2f, terrain %.2f" % [entry["id"], entry["y"], ground])
	_check_critical_path(world, problems)
	_check_scenes_and_rest(world, problems)
	for i in 90:
		await physics_frame
	var ground := world.height_at(world.player.global_position.x, world.player.global_position.z)
	var drift := absf(world.player.global_position.y - ground)
	print("player rests %.2f m from the terrain at the spawn" % drift)
	if drift > 0.3:
		problems.append("player does not stand on the terrain (%.2f m off)" % drift)
	for problem in problems:
		printerr("PROBLEM: ", problem)
	print("verify_cedar_deep: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	quit(0 if problems.is_empty() else 1)


func _check_critical_path(world: CedarDeepWorld, problems: PackedStringArray) -> void:
	var max_slope := tan(deg_to_rad(MAX_SLOPE_DEGREES))
	for leg: Dictionary in world.layout.critical_legs():
		var pts: Array = leg["pts"]
		var steepest := 0.0
		for i in pts.size() - 1:
			var a := Vector2(float(pts[i][0]), float(pts[i][1]))
			var b := Vector2(float(pts[i + 1][0]), float(pts[i + 1][1]))
			var steps := maxi(1, int(a.distance_to(b) / SAMPLE_STEP))
			var previous := world.height_at(a.x, a.y)
			for s in range(1, steps + 1):
				var p := a.lerp(b, float(s) / steps)
				var h := world.height_at(p.x, p.y)
				steepest = maxf(steepest, absf(h - previous) / (a.distance_to(b) / steps))
				previous = h
		print("leg %-40s steepest %.0f deg" % [leg["name"], rad_to_deg(atan(steepest))])
		if steepest > max_slope:
			problems.append("leg %s: slope %.0f deg" % [leg["name"], rad_to_deg(atan(steepest))])


func _check_scenes_and_rest(world: CedarDeepWorld, problems: PackedStringArray) -> void:
	var found := {}
	for trigger in get_nodes_in_group("scene_trigger"):
		found[String(trigger.name)] = true
	for entry: Dictionary in world.layout.pois():
		for scene_id: String in entry["dialogue"]:
			if not found.has(scene_id):
				problems.append("no trigger for scene %s" % scene_id)
			if world.lighting.preset_for_scene(scene_id) == "":
				problems.append("scene %s has no light preset" % scene_id)
	if get_nodes_in_group("creature_placeholder").size() != 2:
		problems.append("expected two creature placeholders")
	if get_nodes_in_group("rest_point").size() != 4:
		problems.append("expected four rest points")
	if get_nodes_in_group("humbaba_fire").size() != 7:
		problems.append("expected seven fires")
	var before := world.current_preset
	var after := world.rest("C02a")
	print("rest moves the light %s -> %s" % [before, after])
	if after == "" or after == before:
		problems.append("rest did not advance the light")
