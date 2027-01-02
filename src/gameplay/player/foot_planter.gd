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
##
## Where the land is drawn with relief (DrawnGround), heel and ball of the foot
## rest on the drawn stones and in the drawn ruts, over the smooth physics.
##
## On stairs (`follow_steps`) the ground of each foot is kept in the world, not
## measured from a body that climbs: a foot stays on its tread while Wren goes up,
## it rises before the next riser, and the pelvis goes down only as far as the
## legs need. Nothing here is tied to one body: lengths come from the skeleton.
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
	## Height of the ankle in the clip over its rest (m).
	var lift: float = 0.0
	## Drawn relief under the foot: metres at the ankle, slope along the sole.
	var relief: float = 0.0
	var slope: Vector2 = Vector2.ZERO
	## Where the relief was read last, the way of the toes, what heel and ball found.
	var read_at: Vector2 = Vector2.INF
	var read_way: Vector2 = Vector2.ZERO
	var pads: Vector2 = Vector2.ZERO
	var read_ago: float = 0.0
	var last_shown: Vector2 = Vector2.ZERO
	## On stairs: height (world) and normal of the tread read last, where, how far
	## over it the foot still is after crossing an edge, and the tread's height
	## over the body's floor.
	var tread: float = 0.0
	var tread_normal: Vector3 = Vector3.UP
	var tread_at: Vector3 = Vector3.ZERO
	var over: float = 0.0
	var stand: float = 0.0
	## Horizontal world offset that keeps the boot out of the risers.
	var fit: Vector3 = Vector3.ZERO
	## How long the leg was, hip to ankle, and how much longer it may get this frame.
	var reach: float = 0.0
	var room: float = 0.0
	## How much shorter.
	var fold: float = 0.0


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
## The sole follows the ground fully up to the first ankle lift (m), and not at
## all from the second.
const FLAT_LIFT := 0.03
const HIGH_LIFT := 0.18
## A planted foot moves in the world slower than this (m/s), or than this share
## of the body's speed when that is more.
const PLANT_SPEED := 0.5
const PLANT_SPEED_SHARE := 0.6
## The spring of a landing: stiffness (rad/s), share of the fall speed that
## becomes downward speed of the pelvis, and the deepest it goes (m).
const DIP_RATE := 13.0
const DIP_GAIN := 0.75
const DIP_MAX := 0.2
## The two ends of Wren's sole on the drawn relief: how far behind the ankle the
## heel rests, how far before the toe joint the ball does, and their radius (m).
const HEEL_BACK := 0.03
const BALL_AHEAD := 0.01
const PAD := 0.04
## The most that stones tip the sole along its length (rise over run).
const STONE_SLOPE := 0.2
## How fast (1/s) the foot follows the relief, and how far ahead (s, m) of a
## moving foot it is read, so that the foot is not late when it lands.
const RELIEF_RATE := 24.0
## Seconds to stand fully on the relief after a landing: a foot that comes down
## fast would sink in a stone if it waited for `blend_time`.
const RELIEF_BLEND := 0.06
const RELIEF_AHEAD := 0.035
const RELIEF_FARTHEST := 0.15
## A foot that moved or turned less than this (m, cosine) keeps what it read for
## so many seconds: the relief may have been turned on under a standing Wren.
const RELIEF_SAME := 0.005
const RELIEF_SAME_WAY := 0.998
const RELIEF_KEPT := 0.25
## On stairs, how fast (1/s) a foot settles on a new tread in the air and in stance.
const TREAD_RATE := 22.0
const TREAD_RATE_HELD := 40.0
## A foot in the air goes along the slope over the edges of the treads, and comes
## down on its own tread between the second and the first of these ankle lifts (m).
const TREAD_LIFT := Vector2(0.02, 0.26)
## The tread of a foot coming down is looked for where it will land: it falls at
## about this speed (m/s), for no longer than so many seconds.
const TREAD_FALL := 1.6
const TREAD_AHEAD := 0.08
## Going down, the foot in the air is lifted less by this share: the edges are
## behind it, and a leg folded high has to open too fast to land. All of it when
## the body falls this fast (m/s).
const LOW_SWING := 0.5
const GOING_DOWN := 1.0
## Stiffness (rad/s) of the spring that takes the pelvis down on stairs, and back up:
## a spring starts and stops without a jerk, and a slow way up keeps the body level
## from one step to the next.
const STEP_PELVIS_DOWN := 20.0
const STEP_PELVIS_UP := 8.0
## The deepest it goes (m): lower, and Wren would go down the stairs squatting.
const STEP_PELVIS_MAX := 0.2
## The fastest a leg opens and folds on stairs, in lengths of the leg a second: in the air,
## and, only to open, with the foot down.
const OPEN_SPEED := 4.5
const OPEN_SPEED_HELD := 6.0
const FOLD_SPEED := 5.0
## The pelvis counts a leg fully up to the first ankle lift (m), so that the
## toes push off from the tread, and not at all from the second.
const REACH_LIFT := 0.09
const REACH_FREE := 0.2
## On stairs a leg gets no longer than the first share of thigh plus shin before
## the pelvis goes down for it, and gives way softly from the second on: a leg that
## goes straight at once makes the knee snap.
const STEP_EXTENSION := 0.975
const SOFT_EXTENSION := 0.94
## The most (m) the smooth slope of the body lies over its treads.
const TREAD_COVER := 0.3
## A foot this high (m) looks the whole way ahead; one about to land looks only
## under itself, or it would stay up for a tread it does not reach.
const TREAD_AHEAD_LIFT := 0.14
## Free stone left between a boot and a riser (m), and how high over its tread the
## riser is looked for.
const FIT_ROOM := 0.01
const FIT_HEIGHT := 0.06
## How fast (1/s) a boot moves off a riser.
const FIT_RATE := 30.0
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
## Follows single steps closely, for lands whose stairs have real treads under the
## smooth slope of the body. Raise `max_raise` and `max_drop` with it.
@export var follow_steps: bool = false
## Physics layers of the treads under such a slope. Where the slope covers one of
## them by less than TREAD_COVER, the foot stands on the tread.
@export_flags_3d_physics var step_mask: int = 0
## How far the boot goes before and behind the ankle (m): on stairs that much is kept
## out of the risers.
@export var sole_ahead: float = 0.195
@export var sole_behind: float = 0.075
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
## How far a soft ground lets her down (m): the whole body is shown that much lower.
var sink := 0.0

var _legs: Array[Leg] = []
var _hips: int = -1
var _weight: float = 0.0
var _relief_weight: float = 0.0
var _pelvis: float = 0.0
var _pelvis_speed: float = 0.0
## How much the body is going down a stair, 0 to 1.
var _going_down: float = 0.0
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
	_pelvis_speed = 0.0
	_relief_weight = 0.0
	for leg in _legs:
		leg.lock.clear()
		leg.contact = false
		leg.reach = 0.0
		leg.relief = 0.0
		leg.slope = Vector2.ZERO
		leg.read_at = Vector2.INF
		leg.fit = Vector3.ZERO


## Touchdown at `fall_speed` m/s: the knees take it and spring back, deeper the
## harder the fall.
func impact(fall_speed: float) -> void:
	_dip_speed -= maxf(fall_speed, 0.0) * DIP_GAIN


## The dip of a landing after `delta` seconds. Returns [offset, speed]. Pure.
static func dip_step(offset: float, speed: float, delta: float) -> Array[float]:
	var next := spring_step(offset, speed, DIP_RATE, delta)
	return [maxf(next[0], -DIP_MAX), next[1]]


## Critically damped spring back to zero, `rate` in rad/s. Returns [offset, speed]. Pure.
static func spring_step(offset: float, speed: float, rate: float, delta: float) -> Array[float]:
	var pull := speed + rate * offset
	var decay := exp(-rate * delta)
	return [(offset + pull * delta) * decay, (speed - rate * pull * delta) * decay]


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


## `target` brought nearer to the hip as the leg gets straight, so that the knee
## opens slower and slower instead of all at once. Pure.
static func soft_reach(hip: Vector3, knee: Vector3, ankle: Vector3, target: Vector3) -> Vector3:
	var whole := hip.distance_to(knee) + knee.distance_to(ankle)
	var soft := whole * SOFT_EXTENSION
	var room := whole * MAX_EXTENSION - soft
	var wanted := hip.distance_to(target)
	if wanted <= soft:
		return target
	var reach := soft + room * (1.0 - exp(-(wanted - soft) / room))
	return hip + (target - hip) * (reach / wanted)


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
## `left` and `right` metres. It rises only by `highest`: the drawn stones that
## both feet stand on, which the body itself knows nothing of.
static func pelvis_offset(left: float, right: float, deepest: float, highest: float = 0.0) -> float:
	return clampf(minf(left, right), -deepest, maxf(highest, 0.0))


## A stiff sole on what its two ends found: `heel` and `ball` metres up, `back`
## and `ahead` metres from the ankle. `flat` goes from 1 (foot level) to 0 (heel
## high: only the ball counts). Returns the metres at the ankle and the slope.
static func lay_sole(heel: float, ball: float, back: float, ahead: float, flat: float) -> Vector2:
	var slope := clampf((ball - heel) / (back + ahead), -STONE_SLOPE, STONE_SLOPE)
	# Past the limit the higher end is the one that touches.
	var ankle := ball - slope * ahead if ball > heel else heel + slope * back
	return Vector2(lerpf(ball, ankle, flat), slope)


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or delta <= 0.0 or not _find_bones(skeleton):
		return
	_weight = move_toward(_weight, clampf(active_weight, 0.0, 1.0), delta / blend_time)
	_relief_weight = move_toward(_relief_weight, active_weight, delta / RELIEF_BLEND)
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
	var down := clampf(-travel.y / delta / GOING_DOWN, 0.0, 1.0)
	_going_down = lerpf(_going_down, down, 1.0 - exp(-ground_rate * delta))
	_last_origin = origin

	var feet: Array[Transform3D] = []
	for leg in _legs:
		var foot := skeleton.get_bone_global_pose(leg.foot)
		feet.append(foot)
		_track(skeleton, leg, space * foot.origin, body_speed, yaw, delta)
	_fresh = false

	var weight := current_weight()
	var lowest := 0.0
	if follow_steps:
		for i in _legs.size():
			lowest = minf(lowest, _reach_drop(skeleton, _legs[i], feet[i].origin))
		lowest = maxf(lowest, -STEP_PELVIS_MAX)
		var stiff := STEP_PELVIS_DOWN if lowest < _pelvis else STEP_PELVIS_UP
		var next := spring_step(_pelvis - lowest, _pelvis_speed, stiff, delta)
		_pelvis = lowest + next[0]
		_pelvis_speed = next[1]
	else:
		lowest = pelvis_offset(
			_legs[0].height + _legs[0].relief,
			_legs[1].height + _legs[1].relief,
			max_drop,
			minf(_legs[0].relief, _legs[1].relief)
		)
		_pelvis = lerpf(_pelvis, lowest, 1.0 - exp(-pelvis_rate * delta))
	var hips := skeleton.get_bone_global_pose(_hips)
	var dip := dip_step(_dip, _dip_speed, delta)
	_dip = dip[0]
	_dip_speed = dip[1]
	hips.origin += space.basis.inverse() * Vector3(0.0, (_pelvis - sink) * weight + _dip, 0.0)
	skeleton.set_bone_global_pose(_hips, hips)

	for i in _legs.size():
		_pose_leg(skeleton, _legs[i], feet[i], weight)


## Reads one foot: stance, lock and the ground under it.
func _track(
	skeleton: Skeleton3D, leg: Leg, world: Vector3, body_speed: float, yaw: float, delta: float
) -> void:
	var foot := skeleton.get_bone_global_pose(leg.foot)
	var toe := skeleton.get_bone_global_pose(leg.toe)
	leg.lift = foot.origin.y - skeleton.get_bone_global_rest(leg.foot).origin.y
	var lift := minf(leg.lift, toe.origin.y - skeleton.get_bone_global_rest(leg.toe).origin.y)
	var speed := 0.0
	if not _fresh:
		speed = Vector2(world.x - leg.last_world.x, world.z - leg.last_world.z).length() / delta
	leg.last_world = world
	leg.contact = is_contact(lift, speed, body_speed, leg.contact)
	leg.room = (OPEN_SPEED_HELD if leg.contact else OPEN_SPEED) * delta
	leg.fold = INF if leg.contact else FOLD_SPEED * delta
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
	var drawn := false
	var under := _ground(at, floor_y)
	var ahead := _ground(toe_at, floor_y)
	if not under.is_empty():
		height = (under["position"] as Vector3).y - floor_y
		normal = under["normal"]
		drawn = DrawnGround.holds(under.get("collider"))
	if not ahead.is_empty():
		# A step edge under the toes: stand on it, do not sink them into it.
		var point: Vector3 = ahead["position"]
		var run := Vector3(point.x - at.x, 0.0, point.z - at.z)
		var expected := floor_y + height - (normal.x * run.x + normal.z * run.z) / normal.y
		if point.y - expected > 0.05 and point.y - floor_y > height:
			height = point.y - floor_y
			normal = ahead["normal"]
			drawn = false
	var blend := 1.0 if _fresh else 1.0 - exp(-ground_rate * delta)
	if follow_steps:
		height = _follow_tread(leg, at, toe_at, floor_y, height, normal, delta)
		leg.height = clampf(height, -max_drop, max_raise)
	else:
		leg.height = lerpf(leg.height, clampf(height, -max_drop, max_raise), blend)
	# Not slerp: between almost equal normals its axis is not always a unit vector for the engine.
	leg.normal = leg.normal.lerp(normal.normalized(), blend).normalized()
	_track_relief(leg, at, toe_at, drawn, delta)


## Height over the body's floor at which to show a foot on stairs, when the tread
## under it is at `height`. In the air it goes along the slope over the edges;
## in stance the tread holds it, whatever the body does.
func _follow_tread(
	leg: Leg,
	at: Vector3,
	toe_at: Vector3,
	floor_y: float,
	height: float,
	normal: Vector3,
	delta: float
) -> float:
	var moved := Vector3.ZERO if _fresh else at - leg.tread_at
	moved.y = 0.0
	var away := 0.0
	var slope := height
	var landing := at
	if not leg.contact and not _fresh:
		away = smoothstep(TREAD_LIFT.x, TREAD_LIFT.y, leg.lift)
		var ahead := moved / delta * clampf(leg.lift / TREAD_FALL, 0.0, TREAD_AHEAD)
		var next := _ground(at + ahead, floor_y)
		if not next.is_empty():
			height = (next["position"] as Vector3).y - floor_y
			normal = next["normal"]
			landing = at + ahead
		slope = _slope_height(at, floor_y, height)
	var tread := floor_y + height
	var fit := _fit_boot(Vector3(landing.x, tread, landing.z), toe_at - at) * (1.0 - away)
	leg.fit = fit if _fresh else leg.fit.lerp(fit, 1.0 - exp(-FIT_RATE * delta))
	if _fresh:
		leg.over = 0.0
	else:
		var jump := tread_step(0.0, leg.tread, leg.tread_normal, moved, tread)
		leg.over += jump * (1.0 - away)
		leg.over *= exp(-(TREAD_RATE_HELD if leg.contact else TREAD_RATE) * delta)
	leg.tread = tread
	leg.tread_normal = normal
	leg.tread_at = at
	leg.stand = height
	return lerpf(height, slope - leg.lift * LOW_SWING * _going_down, away) + leg.over


## How far a boot with its ankle over `spot`, on a tread, must move to be clear of the
## risers before and behind it; `way` is where its toes point.
func _fit_boot(spot: Vector3, way: Vector3) -> Vector3:
	way.y = 0.0
	way = way.normalized()
	var ahead := _riser(spot, way, sole_ahead + FIT_ROOM)
	var behind := _riser(spot, -way, sole_behind + FIT_ROOM)
	return way * fit_boot(ahead - sole_ahead, behind - sole_behind)


## How far forward (m, negative is back) a boot goes to have FIT_ROOM at both ends, when it
## has `ahead` and `behind` now. Between two risers too near for it, it stays in the middle. Pure.
static func fit_boot(ahead: float, behind: float) -> float:
	var most := ahead - FIT_ROOM
	var least := FIT_ROOM - behind
	return (most + least) * 0.5 if least > most else clampf(0.0, least, most)


## The distance of the riser met from `spot` along `way`, INF when there is none within `reach`.
func _riser(spot: Vector3, way: Vector3, reach: float) -> float:
	if step_mask == 0 or not is_inside_tree():
		return INF
	var from := spot + Vector3.UP * FIT_HEIGHT
	var query := PhysicsRayQueryParameters3D.create(from, from + way * reach, step_mask)
	var hit := get_skeleton().get_world_3d().direct_space_state.intersect_ray(query)
	return INF if hit.is_empty() else from.distance_to(hit["position"])


## Height over the body's floor of the smooth slope at `at`, or `other` without one.
func _slope_height(at: Vector3, floor_y: float, other: float) -> float:
	var hit := _ground(at, floor_y, false)
	return other if hit.is_empty() else (hit["position"] as Vector3).y - floor_y


## How far a foot is shown over the ground just read, `now`, so that it does not
## jump: `over` is how far it was, over ground at `before` with `normal`, `moved`
## metres ago. On a slope or a level the value stays; an edge adds to it. Pure.
static func tread_step(
	over: float, before: float, normal: Vector3, moved: Vector3, now: float
) -> float:
	var expected := before - (normal.x * moved.x + normal.z * moved.z) / maxf(normal.y, 0.1)
	return over + expected - now


## How far (negative, m) the pelvis must go down for the leg to reach its tread,
## less and less as the foot is lifted.
func _reach_drop(skeleton: Skeleton3D, leg: Leg, ankle: Vector3) -> float:
	var hip := skeleton.get_bone_global_pose(leg.thigh).origin
	var knee := skeleton.get_bone_global_pose(leg.shin).origin
	var longest := (hip.distance_to(knee) + knee.distance_to(ankle)) * STEP_EXTENSION
	var to_local := skeleton.global_transform.basis.inverse()
	var target := ankle + to_local * (leg.lock.correction + leg.fit + Vector3(0.0, leg.stand, 0.0))
	var low := 1.0 - smoothstep(REACH_LIFT, REACH_FREE, leg.lift)
	return minf(reach_height(hip, target, longest) - hip.y, 0.0) * low


## The highest a hip straight over or beside `target` may stand with a leg of
## `longest` metres. Pure.
static func reach_height(hip: Vector3, target: Vector3, longest: float) -> float:
	var aside := Vector2(target.x - hip.x, target.z - hip.z).length()
	return target.y + sqrt(maxf(longest * longest - aside * aside, 0.0))


## Follows the drawn relief under the sole; `at` and `toe_at` are where ankle and
## toe joint are shown over the ground, `drawn` whether there is any relief.
func _track_relief(leg: Leg, at: Vector3, toe_at: Vector3, drawn: bool, delta: float) -> void:
	var spot := Vector2(at.x, at.z)
	var moved := Vector2.ZERO if _fresh else (spot - leg.last_shown) / delta
	leg.last_shown = spot
	var wanted := Vector3.ZERO
	# A held foot does not turn with the body.
	var way := Vector2(toe_at.x - at.x, toe_at.z - at.z).rotated(-leg.lock.twist)
	var ahead := way.length() + BALL_AHEAD
	if drawn and ahead > BALL_AHEAD * 2.0:
		way = way.normalized()
		spot += (moved * RELIEF_AHEAD).limit_length(RELIEF_FARTHEST)
		leg.read_ago += delta
		var same := spot.distance_to(leg.read_at) < RELIEF_SAME and leg.read_ago < RELIEF_KEPT
		same = same and way.dot(leg.read_way) > RELIEF_SAME_WAY
		# High in the swing the ground does not matter: it is read again on the way down.
		var high := leg.lift > HIGH_LIFT and leg.read_at.is_finite()
		if not same and not high:
			leg.read_at = spot
			leg.read_ago = 0.0
			leg.read_way = way
			leg.pads = Vector2(
				DrawnGround.rest(spot - way * HEEL_BACK, way, PAD),
				DrawnGround.rest(spot + way * ahead, way, PAD)
			)
		var flat := 1.0 - smoothstep(FLAT_LIFT, HIGH_LIFT, leg.lift)
		var sole := lay_sole(leg.pads.x, leg.pads.y, HEEL_BACK, ahead, flat)
		wanted = Vector3(sole.x, way.x * sole.y, way.y * sole.y)
	elif leg.relief == 0.0 and leg.slope == Vector2.ZERO:
		return
	else:
		leg.read_at = Vector2.INF
	var blend := 1.0 if _fresh else 1.0 - exp(-RELIEF_RATE * delta)
	leg.relief = lerpf(leg.relief, wanted.x, blend)
	leg.slope = leg.slope.lerp(Vector2(wanted.y, wanted.z), blend)
	if not drawn and absf(leg.relief) < 0.0005:
		leg.relief = 0.0
		leg.slope = Vector2.ZERO


## Keeps a leg from opening all at once towards a tread far below, and one in the air from
## folding all at once.
func _bend_slowly(
	leg: Leg, hip: Vector3, knee: Vector3, ankle: Vector3, target: Vector3
) -> Vector3:
	var wanted := hip.distance_to(target)
	if leg.reach > 0.0:
		var whole := hip.distance_to(knee) + knee.distance_to(ankle)
		var length := clampf(wanted, leg.reach - leg.fold * whole, leg.reach + leg.room * whole)
		target = hip + (target - hip) * (length / wanted)
	leg.reach = hip.distance_to(target)
	return target


## The walkable ground under the foot at `at`, or an empty Dictionary.
func _ground(at: Vector3, floor_y: float, treads: bool = true) -> Dictionary:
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
		var space := get_skeleton().get_world_3d().direct_space_state
		hit = space.intersect_ray(query)
		if treads and follow_steps and step_mask != 0:
			query.collision_mask = step_mask
			hit = tread_under(hit, space.intersect_ray(query))
	if hit.is_empty() or (hit["normal"] as Vector3).y < cos(deg_to_rad(max_ground_slope)):
		return {}
	return hit


## What the foot stands on, between what a ray found on the `slope` of the body and
## on the `tread` under it. Pure.
static func tread_under(slope: Dictionary, tread: Dictionary) -> Dictionary:
	if tread.is_empty():
		return slope
	if slope.is_empty():
		return tread
	var cover := (slope["position"] as Vector3).y - (tread["position"] as Vector3).y
	return tread if cover < TREAD_COVER else slope


## Moves one leg so the foot lands on its target, then lays the sole.
func _pose_leg(skeleton: Skeleton3D, leg: Leg, animated: Transform3D, weight: float) -> void:
	var to_local := skeleton.global_transform.basis.inverse()
	var offset := (leg.lock.correction + leg.fit + Vector3(0.0, leg.height - sink, 0.0)) * weight
	offset.y += leg.relief * _relief_weight
	var target := animated.origin + to_local * offset
	var hip := skeleton.get_bone_global_pose(leg.thigh)
	var knee := skeleton.get_bone_global_pose(leg.shin)
	var ankle := skeleton.get_bone_global_pose(leg.foot)
	if follow_steps:
		target = soft_reach(hip.origin, knee.origin, ankle.origin, target)
		target = _bend_slowly(leg, hip.origin, knee.origin, ankle.origin, target)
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
	var near := 1.0 - smoothstep(FLAT_LIFT, HIGH_LIFT, leg.lift)
	var normal := leg.normal
	if leg.slope != Vector2.ZERO:
		normal = normal / normal.y - Vector3(leg.slope.x, 0.0, leg.slope.y)
	normal = (to_local * normal).normalized()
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
