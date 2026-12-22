## Fallen trunks and cut stumps of an arena: modelled alders around the simple colliders that the
## fight relies on, so covers and charges keep their measures.
class_name ArenaWood
extends RefCounted

const LAYER_WORLD := 1
const LOG := "tree_alder_log_a"
const STUMP := "tree_alder_stump_a"
const LOD_ENDS: Array[float] = [24.0, 66.0]
const VISIBLE_TO := 260.0
## Radius of the collider of a trunk, length of the model and how much it is thickened.
const LOG_RADIUS := 0.6
const LOG_LENGTH := 8.7
const LOG_THICKNESS := 1.3
const STUMP_RADIUS := 0.45
const STUMP_HEIGHT := 0.8
const STUMP_SCALE := Vector3(0.68, 0.46, 0.68)


## Adds one solid trunk for each entry of `logs`: x, z, len (m), yaw (degrees).
static func add_logs(root: Node3D, logs: Array, height_at: Callable) -> void:
	var mesh := TreeLibrary.mesh(LOG, "alder", LOD_ENDS)
	for i in logs.size():
		var data: Dictionary = logs[i]
		var length := float(data["len"])
		var body := StaticBody3D.new()
		body.name = "Log%d" % i
		body.collision_layer = LAYER_WORLD
		body.position = _ground(float(data["x"]), float(data["z"]), height_at)
		body.position.y += LOG_RADIUS
		body.rotation_degrees.y = float(data["yaw"])
		var collider := _cylinder(LOG_RADIUS, length)
		collider.rotation_degrees.x = 90.0
		body.add_child(collider)
		var trunk := MeshInstance3D.new()
		trunk.mesh = mesh
		trunk.visibility_range_end = VISIBLE_TO
		trunk.position.y = -LOG_RADIUS
		trunk.rotation_degrees.y = 90.0
		trunk.scale = Vector3(length / LOG_LENGTH, LOG_THICKNESS, LOG_THICKNESS)
		body.add_child(trunk)
		root.add_child(body)


## Adds the stumps, one [x, z] each, as one body and one MultiMesh.
static func add_stumps(root: Node3D, points: Array, height_at: Callable) -> void:
	var body := StaticBody3D.new()
	body.name = "Stumps"
	body.collision_layer = LAYER_WORLD
	root.add_child(body)
	var stumps := MultiMesh.new()
	stumps.transform_format = MultiMesh.TRANSFORM_3D
	stumps.mesh = TreeLibrary.mesh(STUMP, "alder", LOD_ENDS)
	stumps.instance_count = points.size()
	for i in points.size():
		var at := _ground(float(points[i][0]), float(points[i][1]), height_at)
		var turn := Basis(Vector3.UP, float(hash(i) % 628) * 0.01)
		stumps.set_instance_transform(i, Transform3D(turn.scaled_local(STUMP_SCALE), at))
		var collider := _cylinder(STUMP_RADIUS, STUMP_HEIGHT)
		collider.position = at + Vector3.UP * STUMP_HEIGHT * 0.5
		body.add_child(collider)
	var instance := MultiMeshInstance3D.new()
	instance.name = "StumpModels"
	instance.multimesh = stumps
	instance.visibility_range_end = VISIBLE_TO
	root.add_child(instance)


static func _ground(x: float, z: float, height_at: Callable) -> Vector3:
	return Vector3(x, float(height_at.call(x, z)), z)


static func _cylinder(radius: float, height: float) -> CollisionShape3D:
	var shape := CylinderShape3D.new()
	shape.radius = radius
	shape.height = height
	var collider := CollisionShape3D.new()
	collider.shape = shape
	return collider
