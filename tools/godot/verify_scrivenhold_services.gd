## Wren herself uses the places of the west district of Scrivenhold: climbs the Index Tower, rides
## the book hoist up and down, waits under it, walks through the hot wax and reaches every counter.
##
## Usage: godot --headless --path . res://tools/godot/verify_scrivenhold_services.tscn
extends Node

const LEVEL := "res://src/levels/scrivenhold/scrivenhold_world.tscn"
const SERVICES := "res://src/levels/scrivenhold/data/scrivenhold_services.json"
const TOWER := Vector3(-39.0, 4.8, 40.0)
const STAIR_START := 300.0
const STAIR_SWEEP := 560.0
const HOIST := Vector3(-33.0, 8.0, 10.5)

var world: ScrivenholdWorld
var problems := PackedStringArray()


func _ready() -> void:
	world = (load(LEVEL) as PackedScene).instantiate()
	add_child(world)
	for i in 90:
		await get_tree().physics_frame
	world.player.read_device_input = false
	world.player.camera_rig = null
	world.player.camera_yaw = 0.0
	await _climb_tower()
	await _ride_hoist()
	await _touch_wax()
	await _reach_counters()
	for problem in problems:
		printerr("PROBLEM: ", problem)
	print("services: ", "OK" if problems.is_empty() else "%d problems" % problems.size())
	get_tree().quit(0 if problems.is_empty() else 1)


func _put(at: Vector3) -> void:
	world.player.velocity = Vector3.ZERO
	world.player.global_position = at
	for i in 30:
		await get_tree().physics_frame


## Walks to `goal` with the stick alone. False if Wren does not get there.
func _walk(goal: Vector3, seconds := 6.0) -> bool:
	var player := world.player
	for i in roundi(seconds * Engine.physics_ticks_per_second):
		var way := goal - player.global_position
		if Vector2(way.x, way.z).length() < 0.35:
			player.input.move = Vector2.ZERO
			return true
		player.input.move = Vector2(way.x, way.z).normalized() * 0.6
		await get_tree().physics_frame
	player.input.move = Vector2.ZERO
	return false


## A place around the tower, as measured in its model (degrees, metres).
func _around(degrees: float, radius: float) -> Vector3:
	var angle := deg_to_rad(degrees)
	return Vector3(-sin(angle), 0.0, -cos(angle)) * radius


func _climb_tower() -> void:
	# From the front door, between its porch and the wall, onto the first step.
	await _put(TOWER + _around(275.0, 5.4) + Vector3.UP * 0.3)
	await _walk(TOWER + _around(290.0, 5.3))
	for i in 71:
		var angle := STAIR_START + STAIR_SWEEP * i / 70.0
		var radius := 4.85 - 0.4 * i / 70.0
		var goal := TOWER + _around(angle, radius)
		if not await _walk(goal, 3.0):
			problems.append("tower: stuck at step %d, %s" % [i, world.player.global_position])
			return
	print("tower: Wren on the balcony, %s" % world.player.global_position)
	for i in 20:
		await get_tree().physics_frame
	for id in ["hold_index_tower", "hold_market", "hold_mill_village"]:
		if not GameSession.map.is_known(StringName(id)):
			problems.append("tower: %s is not on the map" % id)


func _ride_hoist() -> void:
	var player := world.player
	var hoist := world.find_child("hold_arch_bookhoist*", true, false) as Machine
	if hoist == null:
		for node in get_tree().get_nodes_in_group(Machine.GROUP):
			if node.get("key") == "scrivenhold_bookhoist":
				hoist = node
	await _put(HOIST + Vector3(0.0, 0.2, 3.4))
	if not await _walk(HOIST):
		problems.append("hoist: Wren cannot step on, %s" % player.global_position)
	hoist.use()
	for i in 480:
		await get_tree().physics_frame
	print("hoist: up, Wren at %s" % player.global_position)
	if player.global_position.y < HOIST.y + 4.6:
		problems.append("hoist: it did not carry Wren up")
	if not await _walk(HOIST + Vector3(0.0, 0.0, -5.0)):
		problems.append("hoist: Wren cannot step off, %s" % player.global_position)
	if not await _walk(HOIST):
		problems.append("hoist: Wren cannot step back on, %s" % player.global_position)
	hoist.use()
	for i in 480:
		await get_tree().physics_frame
	if absf(player.global_position.y - HOIST.y) > 0.5:
		problems.append("hoist: not back down, %s" % player.global_position)
	hoist.use()
	await _walk(HOIST + Vector3(0.0, 0.0, 3.0))
	for i in 480:
		await get_tree().physics_frame
	await _walk(HOIST)
	hoist.use()
	for i in 480:
		await get_tree().physics_frame
	if not hoist.moving():
		problems.append("hoist: it came down on Wren")
	await _walk(HOIST + Vector3(0.0, 0.0, 3.0))
	for i in 480:
		await get_tree().physics_frame
	if hoist.moving():
		problems.append("hoist: it did not come down once Wren left")


func _touch_wax() -> void:
	var wax := world.find_child("foundry_spill", true, false) as Node3D
	var health := world.player.find_child("Health*", true, false)
	var before: float = health.get("current")
	await _put(wax.global_position + Vector3(0.0, 0.3, 0.0))
	print("wax: health %.0f -> %.0f" % [before, health.get("current")])
	if float(health.get("current")) >= before:
		problems.append("wax: it does not burn")


## Every counter has a dry place to stand on beside it, within its reach.
func _reach_counters() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SERVICES))
	for row: Dictionary in data["counters"]:
		var node := world.find_child(row["id"], true, false) as Node3D
		var ground := world.height_at(float(row["x"]), float(row["z"]))
		var reached := false
		for turn in 8:
			var side := Vector3.RIGHT.rotated(Vector3.UP, turn * PI / 4.0)
			var from := node.global_position + side * 3.0
			await _put(Vector3(from.x, world.height_at(from.x, from.z) + 0.2, from.z))
			await _walk(node.global_position, 1.5)
			var at := world.player.global_position
			if absf(at.y - ground) < 0.4 and at.distance_to(node.global_position) < 1.6:
				reached = true
				break
		print("%s: %s" % [row["id"], "reached" if reached else "NOT reached"])
		if not reached:
			problems.append("%s: nobody can stand at it" % row["id"])
