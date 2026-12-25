## Gives materials what Godot does not: where the flesh of each bone would be if
## it had inertia. Put it last among the Skeleton3D's modifiers.
##
## For every bone it keeps, in world space: a spring offset (position and turn)
## and how much the joint is bent. [LivingBody] turns
## these into one small texture per mesh, read by living_motion.gdshaderinc.
class_name PoseMemory
extends SkeletonModifier3D

signal updated

## Node that carries the whole character (the skeleton's own if empty).
@export var body: Node3D

## Swings per second of the flesh and how fast they die (damping ratio).
@export var frequency := 1.9
@export var damping := 0.2
## Farthest the flesh goes from the bone: metres and radians.
@export var max_offset := 0.12
@export var max_turn := 0.34
## How many times each bone shares its swing with the bones next to it, so that a
## chain bends in one curve instead of zig-zagging.
@export var smoothing := 2
## A bone jumping faster than this (m/s) was teleported: nothing swings.
@export var teleport_speed := 40.0

## Lagged world transform of every bone (the flesh) and joint bend (radians).
var lagged: Array[Transform3D] = []
var flex := PackedFloat32Array()
## Microseconds spent in the last update (CPU cost of the technique).
var last_cost_usec := 0

var _swing: Array[Vector3] = []
var _turned: Array[Vector3] = []
var _pos: Array[PoseSpring] = []
var _rot: Array[PoseSpring] = []
var _previous: Array[Transform3D] = []
var _velocity: Array[Vector3] = []
var _spin: Array[Vector3] = []
var _at := Vector3.ZERO
var _children: Array[int] = []
var _rest_bend := PackedFloat32Array()


func reset() -> void:
	_previous.clear()


func _process_modification_with_delta(delta: float) -> void:
	advance(delta)


## Public so that tests can drive it without a scene loop.
func advance(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or delta <= 0.0:
		return
	var started := Time.get_ticks_usec()
	var count := skeleton.get_bone_count()
	var root := placed(skeleton)
	var at := placed(body).origin if body != null else root.origin
	# A respawn moves the whole body at once: nothing to swing from, nothing to smear.
	if _previous.size() == count and at.distance_to(_at) > teleport_speed * delta:
		reset()
	_at = at
	var now: Array[Transform3D] = []
	now.resize(count)
	for i in count:
		now[i] = root * skeleton.get_bone_global_pose(i)
	if _previous.size() != count:
		_start(skeleton, now)
	for i in count:
		var move := (now[i].origin - _previous[i].origin) / delta
		var turn := _turn_between(_previous[i].basis, now[i].basis) / delta
		if move.length() > teleport_speed:
			_pos[i].reset()
			_rot[i].reset()
			move = Vector3.ZERO
			turn = Vector3.ZERO
		else:
			_pos[i].kick(move - _velocity[i])
			_rot[i].kick(turn - _spin[i])
		_velocity[i] = move
		_spin[i] = turn
		_pos[i].step(delta, frequency, damping)
		_rot[i].step(delta, frequency, damping)
		_pos[i].limit(max_offset)
		_rot[i].limit(max_turn)
		_swing[i] = _pos[i].offset
		_turned[i] = _rot[i].offset
		flex[i] = maxf(_bend(skeleton, i) - _rest_bend[i], 0.0)
	_swing = _smoothed(skeleton, _swing)
	_turned = _smoothed(skeleton, _turned)
	for i in count:
		var basis := now[i].basis
		var angle := _turned[i].length()
		if angle > 0.0001:
			basis = Basis(_turned[i] / angle, angle) * basis
		lagged[i] = Transform3D(basis, now[i].origin + _swing[i])
	_previous = now
	last_cost_usec = Time.get_ticks_usec() - started
	updated.emit()


func _smoothed(skeleton: Skeleton3D, values: Array[Vector3]) -> Array[Vector3]:
	var out := values
	for pass_ in smoothing:
		var next: Array[Vector3] = out.duplicate()
		for i in out.size():
			var sum := out[i] * 2.0
			var share := 2.0
			var parent := skeleton.get_bone_parent(i)
			if parent >= 0:
				sum += out[parent]
				share += 1.0
			if _children[i] >= 0:
				sum += out[_children[i]]
				share += 1.0
			next[i] = sum / share
		out = next
	return out


## Where a node is drawn: with physics interpolation the plain transform only
## moves on physics ticks, and the springs would buzz at higher frame rates.
static func placed(node: Node3D) -> Transform3D:
	if not node.is_inside_tree():
		return node.transform
	if node.is_physics_interpolated_and_enabled():
		return node.get_global_transform_interpolated()
	return node.global_transform


func _start(skeleton: Skeleton3D, now: Array[Transform3D]) -> void:
	var count := now.size()
	_pos.clear()
	_rot.clear()
	_children.clear()
	_velocity.clear()
	_velocity.resize(count)
	_velocity.fill(Vector3.ZERO)
	_spin = _velocity.duplicate()
	_previous = now.duplicate()
	lagged = now.duplicate()
	flex.resize(count)
	_swing.resize(count)
	_turned.resize(count)
	_rest_bend.resize(count)
	for i in count:
		_pos.append(PoseSpring.new())
		_rot.append(PoseSpring.new())
		var kids := skeleton.get_bone_children(i)
		_children.append(kids[0] if not kids.is_empty() else -1)
	for i in count:
		_rest_bend[i] = _bend(skeleton, i, true)


## Angle between the segment that ends on the bone and the one that leaves it.
func _bend(skeleton: Skeleton3D, bone: int, rest := false) -> float:
	var parent := skeleton.get_bone_parent(bone)
	var child := _children[bone]
	if parent < 0 or child < 0:
		return 0.0
	var a: Vector3
	var b: Vector3
	var c: Vector3
	if rest:
		a = skeleton.get_bone_global_rest(parent).origin
		b = skeleton.get_bone_global_rest(bone).origin
		c = skeleton.get_bone_global_rest(child).origin
	else:
		a = skeleton.get_bone_global_pose(parent).origin
		b = skeleton.get_bone_global_pose(bone).origin
		c = skeleton.get_bone_global_pose(child).origin
	if a.distance_squared_to(b) < 1e-8 or b.distance_squared_to(c) < 1e-8:
		return 0.0
	return (b - a).angle_to(c - b)


static func _turn_between(from: Basis, to: Basis) -> Vector3:
	var q := to.get_rotation_quaternion() * from.get_rotation_quaternion().inverse()
	if q.w < 0.0:
		q = -q
	var angle := q.get_angle()
	if angle < 0.0001:
		return Vector3.ZERO
	return q.get_axis() * angle
