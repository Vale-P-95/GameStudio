## Archimedes' buoyancy for a RigidBody3D: add as a child of the body. Each sample point
## pushes up with the weight of the water its share of the volume displaces, so a body
## floats at the depth its density calls for, rights itself and rides the waves.
class_name Buoyancy
extends Node

const WATER_DENSITY := 1000.0

## Sample points in body space (m). More points, more stable tilting.
@export var points := PackedVector3Array(
	[Vector3(1, 0, 1), Vector3(-1, 0, 1), Vector3(1, 0, -1), Vector3(-1, 0, -1)]
)
## Volume of the body in m3, shared among the points.
@export var volume := 1.0
## Height of the body around a point (m): from there to half under water the force ramps up.
@export var point_height := 0.5
## Drag of water on each point, in 1/s of the point's speed.
@export var water_drag := 1.6
## Height of the still water (m).
@export var water_level := 0.0
## WaterMotion feeding wave height; null keeps the water flat.
var waves: WaterMotion = null


## Fraction of a point's volume under water: 0 above, 1 once `height` deep.
static func submerged(depth: float, height: float) -> float:
	return clampf(depth / maxf(height, 0.001) + 0.5, 0.0, 1.0)


## Upward force (N) of one point.
static func lift(fraction: float, share_volume: float, gravity: float) -> float:
	return WATER_DENSITY * gravity * share_volume * fraction


func _physics_process(_delta: float) -> void:
	var body := get_parent() as RigidBody3D
	if body == null or points.is_empty():
		return
	var gravity := float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	var share := volume / points.size()
	for point in points:
		var offset := body.global_transform.basis * point
		var at := body.global_position + offset
		var surface := water_level
		if waves != null:
			surface += waves.height_at(Vector2(at.x, at.z))
		var fraction := submerged(surface - at.y, point_height)
		if fraction <= 0.0:
			continue
		var speed := body.linear_velocity + body.angular_velocity.cross(offset)
		var drag := -speed * water_drag * fraction * body.mass / points.size()
		body.apply_force(Vector3.UP * lift(fraction, share, gravity) + drag, offset)
