## Puts Wren's feet on the ground that is really there, and keeps a planted foot
## from sliding.
##
## Add it as a child of the Skeleton3D after the modifiers that shape the body
## pose (inertial blend) and before those that follow the legs (CoatLap).
## Each frame it casts rays under both feet, lowers the pelvis when a foot has
## to reach down, bends the legs with a two-bone solve that keeps the animated
## knee direction, and tilts the ankles to the ground. While a foot is in
## stance its world position is held, and released smoothly.
## The skeleton's origin is taken as the floor the clips were made on.
class_name FootPlanter
extends SkeletonModifier3D


## Returned by [method step_lock]: what one foot remembers between frames.
class FootLock:
	extends RefCounted
	var locked: bool = false
	## World position and body yaw where the foot was planted.
	var point: Vector3 = Vector3.ZERO
	var yaw: float = 0.0
	## Horizontal world offset and yaw now added to the animated foot.
	var correction: Vector3 = Vector3.ZERO
	var twist: float = 0.0

	## Forgets the plant and any offset.
	func clear() -> void:
		locked = false
		correction = Vector3.ZERO
		twist = 0.0


class Leg:
	extends RefCounted
	var thigh: int
	var shin: int
	var foot: int
	var toe: int
	var lock: FootLock = FootLock.new()
	var contact: bool = false
	var height: float = 0.0
	var normal: Vector3 = Vector3.UP
	var last_world: Vector3 = Vector3.ZERO


const SIDES: Array[String] = ["L", "R"]
const HIPS_BONE := "DEF-hips"
## Longest the leg gets, as a share of thigh plus shin, so the knee never snaps.
const MAX_EXTENSION := 0.995
## The knee is taken to stand at least this far ahead of the hip-ankle line (m).
const MIN_BEND := 0.025
## Lift over the rest height (m) under which a foot may plant, and over which it
## is let go.
const PLANT_LIFT := 0.07
const RELEASE_LIFT := 0.1
## A planted foot moves in the world slower than this (m/s), or than this share
## of the body's speed when that is more.
const PLANT_SPEED := 0.5
const PLANT_SPEED_SHARE := 0.6
## The spring of a landing: stiffness (rad/s), share of the fall speed that
## becomes downward speed of the pelvis, and the deepest it goes (m).
const DIP_RATE := 13.0
const DIP_GAIN := 0.75
const DIP_MAX := 0.2
## A body that moves further than this in one frame has been teleported (m).
const TELEPORT := 1.0

## How much of the planting is wanted, 0 to 1. Set 0 in the air, rolling,
## sliding and climbing; the change is eased over [member blend_time].
@export_range(0.0, 1.0) var active_weight: float = 1.0
## Seconds for the eased weight to go from 0 to 1.
@export_range(0.01, 1.0) var blend_time: float = 0.18
## Physics layers that count as ground (layer 1 is "world").
@export_flags_3d_physics var ground_mask: int = 1
## The highest step a foot climbs to, and the deepest it reaches down (m).
@export var max_raise: float = 0.35
@export var max_drop: float = 0.3
## The steepest ankle tilt (degrees), and the steepest ground taken as ground.
@export var max_tilt: float = 35.0
@export var max_ground_slope: float = 55.0
## A planted foot is let go past this distance (m) or this turn (degrees).
@export var unlock_distance: float = 0.2
@export var unlock_twist: float = 45.0
## How fast (1/s) a released foot goes back to the clip.
@export var release_rate: float = 12.0
## How fast (1/s) feet and pelvis follow a change of ground.
@export var ground_rate: float = 18.0
@export var pelvis_rate: float = 10.0

## The body left out of the rays. Found among the ancestors when not set.
var body: CollisionObject3D
## Optional replacement for the physics ray: func(from: Vector3, to: Vector3)
## returning {"position", "normal"} or an empty Dictionary.
var ground_query: Callable

var _legs: Array[Leg] = []
var _hips: int = -1
var _weight: float = 0.0
var _pelvis: float = 0.0
var _last_origin: Vector3 = Vector3.ZERO
var _fresh: bool = true
var _dip: float = 0.0
var _dip_speed: float = 0.0


## Lets go of the legs at once, with no easing: for a tumble, where a solve
## half applied would wring the knees. The inertial blend hides the change.
func drop() -> void:
	active_weight = 0.0
	_weight = 0.0
	reset()


## Forgets all locks and smoothing; call after a teleport or respawn.
func reset() -> void:
	_fresh = true
	_pelvis = 0.0
	for leg in _legs:
		leg.lock.clear()
		leg.contact = false


## Touchdown at `fall_speed` m/s: the knees take it and spring back, deeper the
## harder the fall.
func impact(fall_speed: float) -> void:
	_dip_speed -= maxf(fall_speed, 0.0) * DIP_GAIN


## Critically damped spring back to zero. Returns [offset, speed]. Pure.
static func dip_step(offset: float, speed: float, delta: float) -> Array[float]:
	var pull := speed + DIP_RATE * offset
	var decay := exp(-DIP_RATE * delta)
	var next := (offset + pull * delta) * decay
	var next_speed := (speed - DIP_RATE * pull * delta) * decay
	return [maxf(next, -DIP_MAX), next_speed]


## The eased weight now applied (0 to 1).
func current_weight() -> float:
	return smoothstep(0.0, 1.0, _weight)


## True while the foot of `side` ("L" or "R") is held in place.
func is_locked(side: String) -> bool:
	var index := SIDES.find(side)
	return index >= 0 and index < _legs.size() and _legs[index].lock.locked


## Two-bone solve. Returns [knee, ankle] so that the ankle comes as near
## `target` as the leg allows, bending the way the given knee already bends
## (towards `forward` when the leg is straight).
static func solve_leg(
	hip: Vector3, knee: Vector3, ankle: Vector3, target: Vector3, forward: Vector3
) -> Array[Vector3]:
	var upper := hip.distance_to(knee)
	var lower := knee.distance_to(ankle)
	var old_line := ankle - hip
	var new_line := target - hip
	if upper <= 0.0 or lower <= 0.0 or new_line.length() < 0.001 or old_line.length() < 0.001:
		return [knee, ankle]
	var old_axis := old_line.normalized()
	var axis := new_line.normalized()
	# Never straighter than the limit, unless the clip itself already is.
	var longest := maxf((upper + lower) * MAX_EXTENSION, old_line.length())
	var shortest := minf(absf(upper - lower) + 0.05, old_line.length())
	var reach := clampf(new_line.length(), shortest, longest)
	var bend := (knee - hip) - old_axis * (knee - hip).dot(old_axis)
	# A nearly straight leg has no trustworthy bend: lean on `forward`.
	var hint := forward - old_axis * forward.dot(old_axis)
	# Knees only ever bend forward: a straight or locked-back one is pushed there,
	# or a hair of difference would flip it from one frame to the next.
	var ahead := hint.normalized()
	bend += ahead * maxf(MIN_BEND - bend.dot(ahead), 0.0)
	bend = Quaternion(old_axis, axis) * bend
	bend = (bend - axis * bend.dot(axis)).normalized()
	var along := (upper * upper - lower * lower + reach * reach) / (2.0 * reach)
	var out := sqrt(maxf(upper * upper - along * along, 0.0))
	return [hip + axis * along + bend * out, hip + axis * reach]


## Whether a foot is in stance, from its lift over the rest height (m) and its
## horizontal world speed, with hysteresis on `was`.
static func is_contact(lift: float, speed: float, body_speed: float, was: bool) -> bool:
	var limit := maxf(PLANT_SPEED, body_speed * PLANT_SPEED_SHARE)
	if was:
		return lift < RELEASE_LIFT and speed < limit * 1.4
	return lift < PLANT_LIFT and speed < limit


## Advances one foot's lock. `animated` is the foot's world position from the
## clip, `yaw` the body's. Updates `lock.correction` and `lock.twist` without
## jumps: a lock starts where the foot is shown, a release decays.
static func step_lock(
	lock: FootLock,
	contact: bool,
	animated: Vector3,
	yaw: float,
	delta: float,
	distance: float,
	twist: float,
	rate: float
) -> void:
	if lock.locked:
		var wanted := lock.point - animated
		wanted.y = 0.0
		var turned := angle_difference(yaw, lock.yaw)
		if contact and wanted.length() <= distance and absf(turned) <= twist:
			lock.correction = wanted
			lock.twist = turned
			return
		lock.locked = false
	var keep := exp(-rate * delta)
	lock.correction *= keep
	lock.twist *= keep
	# Plant again only once the last release is nearly done.
	if contact and lock.correction.length() < distance * 0.2 and absf(lock.twist) < twist * 0.2:
		lock.locked = true
		lock.point = animated + lock.correction
		lock.yaw = yaw + lock.twist


## The turn that lays a level sole on ground with `normal`, at most
## `limit` radians.
static func tilt_to(normal: Vector3, limit: float) -> Quaternion:
	var up := normal.normalized()
	var axis := Vector3.UP.cross(up)
	if axis.length() < 0.0001:
		return Quaternion.IDENTITY
	return Quaternion(axis.normalized(), minf(Vector3.UP.angle_to(up), limit))


## How far the pelvis goes down (negative, m) for feet that must move by
## `left` and `right` metres.
static func pelvis_offset(left: float, right: float, deepest: float) -> float:
	return clampf(minf(left, right), -deepest, 0.0)


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or delta <= 0.0 or not _find_bones(skeleton):
		return
	_weight = move_toward(_weight, clampf(active_weight, 0.0, 1.0), delta / blend_time)
	if _weight <= 0.0:
		reset()
		return
	var space := skeleton.global_transform
	var origin := space.origin
	if not _fresh and origin.distance_to(_last_origin) > TELEPORT:
		reset()
	var travel := Vector3.ZERO if _fresh else origin - _last_origin
	var body_speed := Vector2(travel.x, travel.z).length() / delta
	var yaw := space.basis.get_euler().y
	_last_origin = origin

	var feet: Array[Transform3D] = []
	for leg in _legs:
		var foot := skeleton.get_bone_global_pose(leg.foot)
		feet.append(foot)
		_track(skeleton, leg, space * foot.origin, body_speed, yaw, delta)
	_fresh = false

	var weight := current_weight()
	var lowest := pelvis_offset(_legs[0].height, _legs[1].height, max_drop)
	_pelvis = lerpf(_pelvis, lowest, 1.0 - exp(-pelvis_rate * delta))
	var hips := skeleton.get_bone_global_pose(_hips)
	var dip := dip_step(_dip, _dip_speed, delta)
	_dip = dip[0]
	_dip_speed = dip[1]
	hips.origin += space.basis.inverse() * Vector3(0.0, _pelvis * weight + _dip, 0.0)
	skeleton.set_bone_global_pose(_hips, hips)

	for i in _legs.size():
		_pose_leg(skeleton, _legs[i], feet[i], weight)


## Reads one foot: stance, lock and the ground under it.
func _track(
	skeleton: Skeleton3D, leg: Leg, world: Vector3, body_speed: float, yaw: float, delta: float
) -> void:
	var foot := skeleton.get_bone_global_pose(leg.foot)
	var toe := skeleton.get_bone_global_pose(leg.toe)
	var lift := minf(
		foot.origin.y - skeleton.get_bone_global_rest(leg.foot).origin.y,
		toe.origin.y - skeleton.get_bone_global_rest(leg.toe).origin.y
	)
	var speed := 0.0
	if not _fresh:
		speed = Vector2(world.x - leg.last_world.x, world.z - leg.last_world.z).length() / delta
	leg.last_world = world
	leg.contact = is_contact(lift, speed, body_speed, leg.contact)
	step_lock(
		leg.lock,
		leg.contact and active_weight > 0.0,
		world,
		yaw,
		delta,
		unlock_distance,
		deg_to_rad(unlock_twist),
		release_rate
	)

	var floor_y := skeleton.global_transform.origin.y
	var at := world + leg.lock.correction
	var toe_at := skeleton.global_transform * toe.origin + leg.lock.correction
	var height := 0.0
	var normal := Vector3.UP
	var under := _ground(at, floor_y)
	var ahead := _ground(toe_at, floor_y)
	if not under.is_empty():
		height = (under["position"] as Vector3).y - floor_y
		normal = under["normal"]
	if not ahead.is_empty():
		# A step edge under the toes: stand on it, do not sink them into it.
		var point: Vector3 = ahead["position"]
		var run := Vector3(point.x - at.x, 0.0, point.z - at.z)
		var expected := floor_y + height - (normal.x * run.x + normal.z * run.z) / normal.y
		if point.y - expected > 0.05 and point.y - floor_y > height:
			height = point.y - floor_y
			normal = ahead["normal"]
	height = clampf(height, -max_drop, max_raise)
	var blend := 1.0 if _fresh else 1.0 - exp(-ground_rate * delta)
	leg.height = lerpf(leg.height, height, blend)
	# Not slerp: between almost equal normals its axis is not always a unit vector for the engine.
	leg.normal = leg.normal.lerp(normal.normalized(), blend).normalized()


## The walkable ground under the foot at `at`, or an empty Dictionary.
func _ground(at: Vector3, floor_y: float) -> Dictionary:
	var from := Vector3(at.x, floor_y + max_raise + 0.15, at.z)
	var to := Vector3(at.x, floor_y - max_drop - 0.05, at.z)
	var hit: Dictionary = {}
	if ground_query.is_valid():
		hit = ground_query.call(from, to)
	elif is_inside_tree():
		var query := PhysicsRayQueryParameters3D.create(from, to, ground_mask)
		if body == null:
			body = _find_body()
		if body != null:
			query.exclude = [body.get_rid()]
		hit = get_skeleton().get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or (hit["normal"] as Vector3).y < cos(deg_to_rad(max_ground_slope)):
		return {}
	return hit


## Moves one leg so the foot lands on its target, then lays the sole.
func _pose_leg(skeleton: Skeleton3D, leg: Leg, animated: Transform3D, weight: float) -> void:
	var to_local := skeleton.global_transform.basis.inverse()
	var offset := (leg.lock.correction + Vector3(0.0, leg.height, 0.0)) * weight
	var target := animated.origin + to_local * offset
	var hip := skeleton.get_bone_global_pose(leg.thigh)
	var knee := skeleton.get_bone_global_pose(leg.shin)
	var ankle := skeleton.get_bone_global_pose(leg.foot)
	# The skeleton faces +Z.
	var solved := solve_leg(hip.origin, knee.origin, ankle.origin, target, Vector3.BACK)
	var turn := Quaternion(
		(knee.origin - hip.origin).normalized(), (solved[0] - hip.origin).normalized()
	)
	skeleton.set_bone_global_pose(leg.thigh, Transform3D(Basis(turn) * hip.basis, hip.origin))
	knee = skeleton.get_bone_global_pose(leg.shin)
	ankle = skeleton.get_bone_global_pose(leg.foot)
	turn = Quaternion(
		(ankle.origin - knee.origin).normalized(), (solved[1] - knee.origin).normalized()
	)
	skeleton.set_bone_global_pose(leg.shin, Transform3D(Basis(turn) * knee.basis, knee.origin))

	# The sole follows the ground fully near the floor, not high in the swing.
	var lift := animated.origin.y - skeleton.get_bone_global_rest(leg.foot).origin.y
	var near := 1.0 - smoothstep(0.03, 0.18, lift)
	var normal := (to_local * leg.normal).normalized()
	var tilt := Quaternion.IDENTITY.slerp(tilt_to(normal, deg_to_rad(max_tilt)), near * weight)
	var twist := Quaternion(Vector3.UP, leg.lock.twist * weight)
	var foot := skeleton.get_bone_global_pose(leg.foot)
	skeleton.set_bone_global_pose(
		leg.foot, Transform3D(Basis(tilt * twist) * animated.basis, foot.origin)
	)


func _find_bones(skeleton: Skeleton3D) -> bool:
	if _legs.size() == SIDES.size():
		return true
	_hips = skeleton.find_bone(HIPS_BONE)
	var found: Array[Leg] = []
	for side in SIDES:
		var leg := Leg.new()
		leg.thigh = skeleton.find_bone("DEF-thigh." + side)
		leg.shin = skeleton.find_bone("DEF-shin." + side)
		leg.foot = skeleton.find_bone("DEF-foot." + side)
		leg.toe = skeleton.find_bone("DEF-toe." + side)
		if mini(mini(leg.thigh, leg.shin), mini(leg.foot, leg.toe)) < 0 or _hips < 0:
			return false
		found.append(leg)
	_legs = found
	return true


func _find_body() -> CollisionObject3D:
	var node := get_parent()
	while node != null and not node is CollisionObject3D:
		node = node.get_parent()
	return node as CollisionObject3D
