## Checks the Cedar Deep blockout: POI heights match the terrain, the critical path stays
## walkable, every scene has a trigger and a light preset, the four rest points advance the
## light, the player stands on the terrain, and a capsule of the player's size walks the paths of
## the gorge and of the loggers' village (bridges and stairs included). Exits with code 1 on any
## problem.
##
## Usage: godot --headless --fixed-fps 60 --path . res://tools/godot/verify_cedar_deep.tscn
extends Node

const SAMPLE_STEP := 2.0
const MAX_SLOPE_DEGREES := 40.0
const POI_HEIGHT_TOLERANCE := 0.6
## Paths walked for real.
const PATHS := ["camp_to_watch", "log_bridge", "pact_return", "conca_path", "conca_grotta"]
## Areas [x0, x1, z0, z1] where the paths above are walked: the gorge, the village, the hollow.
const AREAS := [
	[-50.0, 48.0, -36.0, 104.0], [-60.0, 25.0, 350.0, 440.0], [-56.0, 0.0, 145.0, 203.0]
]
## Ways into the places one can enter, from outside to the middle of the room: the height of the
## floor to start from (0 = on the ground), then the points.
const WAYS_IN := {
	"bridge watch": [0.0, [19.5, 41.3], [22.0, 40.1], [24.9, 38.7], [26.9, 37.8]],
	"house of the lantern":
	[
		25.77,
		[24.0, 262.7],
		[33.1, 266.0],
		[42.4, 269.4],
		[44.0, 270.0],
		[46.0, 270.7],
		[48.1, 274.0]
	],
	"root cave": [0.0, [-28.6, 161.4], [-28.4, 156.5], [-28.0, 153.2]],
}
const RUN := 5.0
const RADIUS := 0.35
const HEIGHT := 1.75
const GRAVITY_STEP := 0.3

var _walker: CharacterBody3D


func _ready() -> void:
	var world: CedarDeepWorld = (
		load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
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
	_check_critical_path(world, problems)
	_check_scenes_and_rest(world, problems)
	for i in 90:
		await get_tree().physics_frame
	var ground := world.height_at(world.player.global_position.x, world.player.global_position.z)
	var drift := absf(world.player.global_position.y - ground)
	print("player rests %.2f m from the terrain at the spawn" % drift)
	if drift > 0.3:
		problems.append("player does not stand on the terrain (%.2f m off)" % drift)
	await _walk_paths(world, problems)
	for problem in problems:
		printerr("PROBLEM: ", problem)
	print("verify_cedar_deep: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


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
				var h := _walk_height(world, p, previous)
				steepest = maxf(steepest, absf(h - previous) / (a.distance_to(b) / steps))
				previous = h
		print("leg %-40s steepest %.0f deg" % [leg["name"], rad_to_deg(atan(steepest))])
		if steepest > max_slope:
			problems.append("leg %s: slope %.0f deg" % [leg["name"], rad_to_deg(atan(steepest))])


func _check_scenes_and_rest(world: CedarDeepWorld, problems: PackedStringArray) -> void:
	var found := {}
	for trigger in get_tree().get_nodes_in_group("scene_trigger"):
		found[String(trigger.name)] = true
	for entry: Dictionary in world.layout.pois():
		for scene_id: String in entry["dialogue"]:
			if not found.has(scene_id):
				problems.append("no trigger for scene %s" % scene_id)
			if world.lighting.preset_for_scene(scene_id) == "":
				problems.append("scene %s has no light preset" % scene_id)
	var creatures := get_tree().get_nodes_in_group("creature_spawn").map(
		func(node: Node) -> String: return node.get_meta("creature_id")
	)
	for id: String in ["humbaba", "sasabonsam", "mapinguari"]:
		if id not in creatures:
			problems.append("missing creature %s" % id)
	# One rest point for each of the layout (outposts add theirs); resting machines are extra.
	var rests := world.layout.pois().filter(
		func(poi: Dictionary) -> bool: return poi["kind"] == "rest"
	)
	if rests.is_empty() or world.get_node("RestPoints").get_child_count() != rests.size():
		problems.append(
			(
				"%d rest points for %d places to rest"
				% [world.get_node("RestPoints").get_child_count(), rests.size()]
			)
		)
	if get_tree().get_nodes_in_group("humbaba_fire").size() != 7:
		problems.append("expected seven fires")
	var before := world.current_preset
	var after := world.rest("C02a")
	print("rest moves the light %s -> %s" % [before, after])
	if after == "" or after == before:
		problems.append("rest did not advance the light")


## Height of the surface a walker coming from the height `from` steps on: the ground, or the
## deck of a bridge or a stair above it when that one is nearer.
func _walk_height(world: CedarDeepWorld, at: Vector2, from: float) -> float:
	var best := world.height_at(at.x, at.y)
	for deck: Array in world.layout.data.get("decks", []):
		var a := Vector2(deck[0], deck[1])
		var b := Vector2(deck[3], deck[4])
		var share := (at - a).dot(b - a) / a.distance_squared_to(b)
		if share < 0.0 or share > 1.0 or at.distance_to(a.lerp(b, share)) > float(deck[6]):
			continue
		var level := lerpf(deck[2], deck[5], share)
		if absf(level - from) < absf(best - from):
			best = level
	return best


## Walks the stretches of the paths that cross the gorge and the village, both ways.
func _walk_paths(world: CedarDeepWorld, problems: PackedStringArray) -> void:
	for creature in get_tree().get_nodes_in_group("creature_spawn"):
		creature.queue_free()
	_walker = CharacterBody3D.new()
	_walker.collision_mask = ObjectPlacer.LAYER_WORLD
	var capsule := CapsuleShape3D.new()
	capsule.radius = RADIUS
	capsule.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = capsule
	collider.position.y = HEIGHT * 0.5
	_walker.add_child(collider)
	world.add_child(_walker)
	world.terrain.collision_target = _walker
	for path: String in PATHS:
		var points: Array[Vector2] = []
		for point: Array in world.layout.paths()[path]["pts"]:
			points.append(Vector2(point[0], point[1]))
		await _follow(world, path, points, problems)
		points.reverse()
		await _follow(world, path + " (back)", points, problems)
	for way: String in WAYS_IN:
		await _enter(world, way, WAYS_IN[way], problems)


func _follow(
	world: CedarDeepWorld, label: String, points: Array[Vector2], problems: PackedStringArray
) -> void:
	var walking := false
	for i in points.size() - 1:
		if not (_is_inside(points[i]) and _is_inside(points[i + 1])):
			walking = false
			continue
		if not walking:
			await _drop(world, points[i])
			walking = true
		if not await _go_to(points[i + 1]):
			problems.append(
				(
					"%s stops before %s, at %s: %s"
					% [label, points[i + 1], _walker.position, _touching()]
				)
			)
			await _drop(world, points[i + 1])


## Walks a way in and out again.
func _enter(world: CedarDeepWorld, label: String, way: Array, problems: PackedStringArray) -> void:
	var points: Array[Vector2] = []
	for point: Array in way.slice(1):
		points.append(Vector2(point[0], point[1]))
	await _drop(world, points[0], way[0])
	var back := points.duplicate()
	back.reverse()
	for goal: Vector2 in points + back:
		if not await _go_to(goal):
			problems.append(
				"%s stops before %s, at %s: %s" % [label, goal, _walker.position, _touching()]
			)
			return
	print("way in: %s" % label)


## Names of what the walker leans on.
func _touching() -> String:
	var names := PackedStringArray()
	for i in _walker.get_slide_collision_count():
		names.append(String((_walker.get_slide_collision(i).get_collider() as Node).name))
	return ", ".join(names)


func _is_inside(at: Vector2) -> bool:
	for area: Array in AREAS:
		if at.x > area[0] and at.x < area[1] and at.y > area[2] and at.y < area[3]:
			return true
	return false


func _go_to(goal: Vector2) -> bool:
	var here := Vector2(_walker.position.x, _walker.position.z)
	for i in int(here.distance_to(goal) / RUN * 60.0 * 1.6) + 20:
		here = Vector2(_walker.position.x, _walker.position.z)
		if here.distance_to(goal) < 0.6:
			return true
		var way := here.direction_to(goal) * RUN
		_walker.velocity = Vector3(way.x, _walker.velocity.y - GRAVITY_STEP, way.y)
		_walker.move_and_slide()
		await get_tree().physics_frame
	return false


func _drop(world: CedarDeepWorld, at: Vector2, deck := 0.0) -> void:
	_walker.position = Vector3(at.x, maxf(world.height_at(at.x, at.y), deck) + 0.6, at.y)
	_walker.velocity = Vector3.ZERO
	# Terrain3D builds its collision around the walker a few frames later.
	for i in 10:
		await get_tree().physics_frame
