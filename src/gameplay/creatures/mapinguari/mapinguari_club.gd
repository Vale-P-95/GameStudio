## The fallen bough the mapinguari rips out of the forest floor and sweeps with. It hangs from the
## bone `prop` of his hand while he holds it, half buried at first so that lifting it tears it from
## the ground; then it flies off on its own, stays on the ground a while and sinks away.
class_name MapinguariClub
extends Node3D

const BONE := "prop"
const MODEL := {
	"model": "tree_cedar_bough_snapped",
	"atlas": "fallen_cedar",
	"lod_ends": [30.0, 90.0],
	"visible_to": 320.0,
}
## The bough of the cedars, made as thick as his fist can close on.
const SIZE := 0.55
## Where he holds it along the X of the model: near the thin end, the splintered one strikes.
const GRIP := Vector3(5.7, 0.14, 0.12)
const MIDDLE := 3.6
const LENGTH := 5.0
const LAYER_WORLD := 1
const LIES_FOR := 7.0
const SINKS_IN := 2.5

var carrier: PhysicsBody3D
var skeleton: Skeleton3D

var _wood: Node3D
var _held := true
var _torn := false
var _last := Vector3.ZERO
var _speed := Vector3.ZERO
var _spin := Vector3.ZERO
var _last_basis := Basis.IDENTITY


func _ready() -> void:
	_wood = TreeLibrary.build(MODEL, Transform3D.IDENTITY)
	_wood.scale = Vector3.ONE * SIZE
	# The thin end in the hand: the model's -X runs along the bone, away from the fist.
	_wood.basis = Basis(Vector3.DOWN, Vector3.RIGHT, Vector3.BACK).scaled(Vector3.ONE * SIZE)
	_wood.position = -(_wood.basis * GRIP)
	add_child(_wood)
	_follow()
	_last = _tip()
	_last_basis = global_basis
	reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	if not _held or delta <= 0.0:
		return
	_follow()
	var tip := _tip()
	_speed = (tip - _last) / delta
	_last = tip
	var turn := (global_basis * _last_basis.inverse()).orthonormalized().get_rotation_quaternion()
	_spin = turn.get_axis() * turn.get_angle() / delta if turn.get_angle() > 0.001 else Vector3.ZERO
	_last_basis = global_basis
	# The moment the splintered end leaves the earth.
	if not _torn and _speed.y > 1.0:
		_torn = true
		var root := Vector3(tip.x, carrier.global_position.y + 0.05, tip.z)
		EarthBurst.at(get_parent(), root, 0.8)


## He opens his hand: the bough keeps the speed it had.
func let_go() -> void:
	if not _held:
		return
	_held = false
	var body := RigidBody3D.new()
	body.mass = 160.0
	body.collision_layer = 0
	body.collision_mask = LAYER_WORLD
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.36 * SIZE
	capsule.height = LENGTH * SIZE
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position = _wood.transform * Vector3(MIDDLE, 0.05, 0.0)
	body.add_child(shape)
	get_parent().add_child(body)
	body.global_transform = global_transform.orthonormalized()
	_wood.reparent(body)
	body.linear_velocity = (_speed * 0.35).limit_length(6.0)
	body.angular_velocity = (_spin * 0.5).limit_length(4.0)
	body.add_collision_exception_with(carrier)
	body.reset_physics_interpolation()
	var fall := body.create_tween()
	fall.tween_interval(LIES_FOR)
	fall.tween_callback(body.set_freeze_enabled.bind(true))
	fall.tween_property(body, ^"position:y", -0.8, SINKS_IN).as_relative()
	fall.tween_callback(body.queue_free)
	queue_free()


func _follow() -> void:
	var pose := skeleton.get_bone_global_pose(skeleton.find_bone(BONE))
	global_transform = (skeleton.global_transform * pose).orthonormalized()


## The splintered end, which strikes.
func _tip() -> Vector3:
	return _wood.to_global(Vector3(1.1, 0.0, 0.0))
