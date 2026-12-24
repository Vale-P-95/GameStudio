## Checks the Stillmere blockout the way design doc section 6, step 13 asks:
## POI heights match the terrain, the critical path never needs deep water or a wall,
## and the player stands on the terrain. Exits with code 1 on any problem.
##
## Usage: godot --headless --path . res://tools/godot/verify_stillmere.tscn
extends Node

const SAMPLE_STEP := 2.0
## Walkable slope limit from the design (5.1): 40 degrees.
const MAX_SLOPE_DEGREES := 40.0
## Deep water starts at 1.3 m (5.1); the critical path must stay out of it.
const DEEP_WATER := 1.3
const POI_HEIGHT_TOLERANCE := 0.6
## The coordinator's limit: wading may cost at most this many extra seconds (design 2.4).
const MAX_WADING_DELAY := 15.0
const WALK_SPEED := 4.5


func _ready() -> void:
	var world: StillmereWorld = (
		load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
	)
	add_child(world)
	await get_tree().process_frame
	get_tree().paused = false
	var problems := PackedStringArray()
	problems.append_array(world.layout.validate())
	_check_poi_heights(world, problems)
	_check_critical_path(world, problems)
	_check_scene_triggers(world, problems)
	for i in 90:
		await get_tree().physics_frame
	var ground := world.height_at(world.player.global_position.x, world.player.global_position.z)
	var drift := absf(world.player.global_position.y - ground)
	print("player rests %.2f m from the terrain at the spawn" % drift)
	if drift > 0.3:
		problems.append("player does not stand on the terrain (%.2f m off)" % drift)
	print(
		(
			"pois: %d, critical path: %.0f m"
			% [world.layout.pois().size(), world.layout.critical_length()]
		)
	)
	for problem in problems:
		printerr("PROBLEM: ", problem)
	print("verify_stillmere: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


func _check_poi_heights(world: StillmereWorld, problems: PackedStringArray) -> void:
	for entry: Dictionary in world.layout.pois():
		var ground := world.height_at(float(entry["x"]), float(entry["z"]))
		if absf(ground - float(entry["y"])) > POI_HEIGHT_TOLERANCE:
			problems.append("%s: JSON y %.2f, terrain %.2f" % [entry["id"], entry["y"], ground])


func _check_critical_path(world: StillmereWorld, problems: PackedStringArray) -> void:
	var max_slope := tan(deg_to_rad(MAX_SLOPE_DEGREES))
	var deep_total := 0.0
	var wading_total := 0.0
	for leg: Dictionary in world.layout.critical_legs():
		var pts: Array = leg["pts"]
		var steepest := 0.0
		var deep := 0.0
		var wading := 0.0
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
				if h < world.layout.water_level() - DEEP_WATER:
					deep += a.distance_to(b) / steps
				elif h < world.layout.water_level() - 0.4:
					wading += a.distance_to(b) / steps
		deep_total += deep
		wading_total += wading
		print(
			(
				"leg %-34s steepest %.0f deg, deep water %.0f m, wading %.0f m"
				% [leg["name"], rad_to_deg(atan(steepest)), deep, wading]
			)
		)
		if steepest > max_slope:
			problems.append(
				(
					"leg %s: slope %.0f deg is over %.0f"
					% [leg["name"], rad_to_deg(atan(steepest)), MAX_SLOPE_DEGREES]
				)
			)
	if deep_total > 0.0:
		problems.append("critical path crosses %.0f m of deep water" % deep_total)
	var delay := wading_total / (WALK_SPEED * StillmereWater.SCALE_WADE) - wading_total / WALK_SPEED
	print(
		(
			"critical path: %.0f m of wading, %.0f m of deep water, %.0f s lost"
			% [wading_total, deep_total, delay]
		)
	)
	if delay > MAX_WADING_DELAY:
		problems.append("wading costs %.0f s, over the %.0f s limit" % [delay, MAX_WADING_DELAY])


func _check_scene_triggers(world: StillmereWorld, problems: PackedStringArray) -> void:
	var expected := {}
	for entry: Dictionary in world.layout.pois():
		for scene_id: String in entry["dialogue"]:
			expected[scene_id] = true
	var found := {}
	for trigger in get_tree().get_nodes_in_group("scene_trigger"):
		found[String(trigger.name)] = true
	for scene_id: String in expected:
		if not found.has(scene_id):
			problems.append("no trigger for scene %s" % scene_id)
	if not expected.has("s1_road_page"):
		problems.append("the onboarding trigger s1_road_page is missing")
	for scene_id: String in world.lighting.scene_presets:
		var preset: String = world.lighting.scene_presets[scene_id]
		if not world.lighting.presets.has(preset):
			problems.append("scene %s uses unknown light preset %s" % [scene_id, preset])
	if get_tree().get_nodes_in_group("creature_spawn").size() != 3:
		problems.append("expected three creature placeholders")
	var flats: Variant = get_tree().get_nodes_in_group("thin_flats")
	if flats.size() != 1:
		problems.append("expected one thin flats area")
	elif (flats[0] as Area3D).collision_mask != 4:
		problems.append("thin flats must watch creature layer 3")
	print("scene triggers: %d, placeholders: 3" % expected.size())
