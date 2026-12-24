## Walks a capsule of Wren's size through the three small nuclei of Cedar Deep: up the spiral
## stair of the rope village, across both bridges and down the other side, onto the broken
## bridge until it gives way, and up the hunters' lookout. Exits with 1 when she gets stuck.
## Usage: godot --headless --path . res://tools/godot/hamlet_walk.tscn
extends Node

const RUN := 4.0
const NEAR := 0.5

var _world: CedarDeepWorld
var _body := CharacterBody3D.new()
var _camera := Camera3D.new()
var _problems := 0


func _ready() -> void:
	_world = load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	_world.with_player = false
	add_child(_world)
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.7
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position.y = 0.85
	_body.add_child(shape)
	_body.collision_mask = ObjectPlacer.LAYER_WORLD
	_body.floor_max_angle = deg_to_rad(50.0)
	_body.floor_snap_length = 0.5
	add_child(_body)
	add_child(_camera)
	_camera.current = true
	var warmup := get_node_or_null("/root/PipelineWarmup")
	if warmup != null:
		warmup.queue_free()
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	await _rope_village()
	await _lookout()
	print("hamlet walk: %d problems" % _problems)
	get_tree().quit(mini(_problems, 1))


func _objects(kind: String) -> Array:
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://src/levels/cedar_deep/data/outposts/funi.json")
	)
	return (data["objects"] as Array).filter(func(o: Dictionary) -> bool: return o["k"] == kind)


## A point of a module: `degrees` from its +X towards its +Z, `radius` from its origin.
func _around(item: Dictionary, degrees: float, radius: float) -> Vector2:
	var local := Vector3(cos(deg_to_rad(degrees)), 0.0, sin(deg_to_rad(degrees))) * radius
	var turned := local.rotated(Vector3.UP, deg_to_rad(float(item["yaw"])))
	return Vector2(float(item["x"]) + turned.x, float(item["z"]) + turned.z)


func _arc(item: Dictionary, from: float, to: float, radius: float) -> Array[Vector2]:
	var points: Array[Vector2] = []
	var steps := int(absf(to - from) / 12.0) + 1
	for i in steps + 1:
		points.append(_around(item, lerpf(from, to, float(i) / steps), radius))
	return points


func _rope_village() -> void:
	var stairs := _objects("forest_spiral_stair")
	var deck := float(stairs[0]["y"]) + 6.0
	# Up the stair of the first cedar: its foot is at 120 degrees, its top at 0.
	var up: Dictionary = stairs[0]
	var down: Dictionary = stairs[1]
	var route: Array[Vector2] = [_around(up, 134.0, 4.2)]
	route.append_array(_arc(up, 120.0, 0.0, 4.2))
	# Round the deck away from the hatch, over to the middle cedar and on to the last one.
	route.append_array(_arc(up, 0.0, -180.0, 4.7))
	var middle: Dictionary = _objects("forest_trunk_ring")[0]
	var toward_last := (
		0.0 if _around(middle, 0.0, 5.0).distance_to(_around(down, 0.0, 0.0)) < 29.0 else 180.0
	)
	route.append(_around(middle, toward_last + 180.0, 5.0))
	route.append_array(_arc(middle, toward_last + 180.0, toward_last + 360.0, 4.7))
	route.append(_around(down, 180.0, 5.0))
	route.append_array(_arc(down, -180.0, 0.0, 4.7))
	route.append_array(_arc(down, 0.0, 120.0, 4.2))
	route.append(_around(down, 134.0, 4.2))
	await _follow("funi", route, deck)


func _lookout() -> void:
	var tower: Dictionary = _objects("forest_hunter_lookout")[0]
	# The stair faces the front of the tower (+Z of the module).
	var foot := _around(tower, 90.0, 6.4)
	await _follow("vedetta", [foot, _around(tower, 90.0, 0.4)] as Array[Vector2], -1.0)


func _follow(label: String, points: Array[Vector2], deck: float) -> void:
	var ground := _world.height_at(points[0].x, points[0].y)
	_body.position = Vector3(points[0].x, ground + 0.3, points[0].y)
	_camera.position = _body.position + Vector3(0.0, 4.0, 6.0)
	_body.velocity = Vector3.ZERO
	for i in 30:
		await get_tree().physics_frame
	var highest := _body.position.y
	for i in range(1, points.size()):
		var goal := points[i]
		var here := Vector2(_body.position.x, _body.position.z)
		var frames := int(here.distance_to(goal) / RUN * 60.0 * 2.0) + 40
		while here.distance_to(goal) > NEAR and frames > 0:
			var way := here.direction_to(goal) * RUN
			var fall := 0.0 if _body.is_on_floor() else _body.velocity.y - 0.3
			_body.velocity = Vector3(way.x, fall, way.y)
			_body.move_and_slide()
			_camera.position = _body.position + Vector3(0.0, 4.0, 6.0)
			await get_tree().physics_frame
			here = Vector2(_body.position.x, _body.position.z)
			highest = maxf(highest, _body.position.y)
			frames -= 1
		if frames <= 0:
			var names := PackedStringArray()
			for k in _body.get_slide_collision_count():
				names.append(String((_body.get_slide_collision(k).get_collider() as Node).name))
			print("%s STUCK at point %d %s, body %s: %s" % [label, i, goal, _body.position, names])
			_problems += 1
			return
	print("%s walked: %d points, highest %.1f (deck %.1f)" % [label, points.size(), highest, deck])
	if deck > 0.0 and highest < deck - 0.4:
		print("%s never reached the deck" % label)
		_problems += 1
