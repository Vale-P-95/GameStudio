## The painted light shafts of a land. They lean along the light that is really there, at every
## hour: whoever looks up along one finds the sun drawn in the sky. StorybookAtmosphere builds them.
class_name LightShafts
extends Node3D

## A low sun lays a shaft down: it grows up to this many times, or it stops short of the crowns.
const LONGEST := 1.6
## Sine of the height of the sun that a shaft of the plain length is made for.
const PLAIN_SINE := 0.85
## The shafts never lie flatter than this (sine of the angle with the ground).
const FLATTEST := 0.12
## They turn again when the sun has moved this much (degrees): too little for an eye to see.
const STEP := 0.02

## The light to follow. Without one the shafts stay as they were built.
var sun: DirectionalLight3D

var _feet := PackedVector3Array()
var _height := 0.0
var _seen := Vector3.ZERO


func _process(_delta: float) -> void:
	if sun == null or not is_visible_in_tree():
		return
	var to_light := sun.global_basis.z
	if _seen == Vector3.ZERO or _seen.angle_to(to_light) > deg_to_rad(STEP):
		_seen = to_light
		lean(global_basis.orthonormalized().inverse() * to_light)


## Takes the shafts that are its children: the ground point of each, and how long they are (m).
func stand(feet: PackedVector3Array, height: float) -> void:
	_feet = feet
	_height = height


## Points every shaft at the light, from its own ground point. `to_light` is in the space of this
## node.
func lean(to_light: Vector3) -> void:
	var axis := axis_of(to_light)
	var stretch := stretch_of(axis)
	# The cylinder's axis is +Y.
	var turned := _basis_from_up(axis) * Basis.from_scale(Vector3(1.0, stretch, 1.0))
	for i in _feet.size():
		var middle := _feet[i] + axis * _height * stretch * 0.5
		(get_child(i) as Node3D).transform = Transform3D(turned, middle)


## Unit vector up a shaft: toward the light, lifted only when that is almost flat on the ground.
static func axis_of(to_light: Vector3) -> Vector3:
	var axis := to_light.normalized()
	if axis.y >= FLATTEST:
		return axis
	var level := Vector2(axis.x, axis.z).normalized() * sqrt(1.0 - FLATTEST * FLATTEST)
	return Vector3(level.x, FLATTEST, level.y).normalized()


## How much longer than its plain length a shaft gets along `axis`.
static func stretch_of(axis: Vector3) -> float:
	return clampf(PLAIN_SINE / maxf(axis.y, 0.01), 1.0, LONGEST)


static func _basis_from_up(up: Vector3) -> Basis:
	var side := up.cross(Vector3.FORWARD)
	if side.length() < 0.01:
		side = up.cross(Vector3.RIGHT)
	side = side.normalized()
	return Basis(side, up, side.cross(up).normalized())
