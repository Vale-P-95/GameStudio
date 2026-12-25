## Keeps a creature's feet on the ground. After the clips have posed the body, a foot that
## stands is held where it landed, whatever the body above it does: brake, turn, reel from a
## blow, pass from one move to another. When the body has gone too far the foot lifts and
## takes a short step. Feet also find the height of the land, and the trunk tilts with it. Where
## the land is drawn with relief (DrawnGround) the feet rest on the drawn stones.
##
## Works on any rig of the pipeline: `hind_upper/lower/foot/toe` and `front_*` for four legs,
## `thigh/shin/foot/toe` for two. Only what is seen from near is worth it (`reach_of_view`).
class_name CreatureFooting
extends SkeletonModifier3D

enum Mode { FREE, PLANTED, STEPPING }

## Shares of the leg's length: a foot lower than LAND is down, higher than LEAVE is up.
const LAND := 0.03
const LEAVE := 0.06
## Farthest a standing foot is held from where the clip wants it, in legs.
const HOLD := 0.24
## The same in a gait, where the clip is about to lift the foot by itself.
const HOLD_IN_GAIT := 0.36
## In a gait a foot is leaving when the clip moves it faster than this share of the body,
## even if it is still low: held longer, it would spring after the leg.
const LEAVING := 0.55
const LEAVING_FAR := 0.05
## Seconds a gait needs to reach the pace of the body: until then the feet step after it.
const GAIT_CATCHES_UP := 0.4
## With everything still, a foot this far from its place steps back under the body.
const SETTLE := 0.09
const SETTLE_AFTER := 0.25
const STEP_TIME := 0.22
const STEP_TIME_IN_GAIT := 0.15
const STEP_LIFT := 0.14
## Legs per second at which a low foot is meant to slide: spins and skids are left alone.
const SKID := 4.5
## How fast a lifted foot forgets where it stood: a spring without overshoot, so that it
## leaves at the speed it had.
const FORGET := 20.0
## Slope: how far up and down a foot looks for the land, in legs, plus the steepest ground
## (rise over run) that a foot far from the middle of the body may find; how fast it follows.
const LAND_REACH := 0.55
const STEEPEST := 0.6
const LAND_EASE := 14.0
## In a gait a foot carried forward clears the ground by this much, in legs.
const CLEARANCE := 0.1
const CLEARANCE_EASE := 18.0
const MAX_TILT := 0.42
const LAYER_WORLD := 1
## Drawn relief: radius of a sole, in legs and in metres at least and at most, how fast the feet
## follow it, and how fast the trunk does, which must not shake with every stone.
const PAD := 0.06
const PAD_LEAST := 0.025
const PAD_MOST := 0.15
const RELIEF_EASE := 20.0
const TRUNK_EASE := 5.0
## A sole that moved less than this (m) keeps the relief it found, for so many seconds: the drawn
## ground around it still changes as Wren comes near.
const RELIEF_SAME := 0.005
const RELIEF_KEPT := 0.2


## One leg: its bones, and where its foot stands.
class Leg:
	var upper := -1
	var lower := -1
	var foot := -1
	## The bone that touches the ground: the toes, or the foot itself.
	var sole := -1
	var front := false
	var length := 1.0
	var mode := Mode.FREE
	## Where the sole is held, in the world.
	var spot := Vector3.ZERO
	## From where the clip puts the sole to where it is shown, on the ground plane.
	var offset := Vector3.ZERO
	var drift := Vector3.ZERO
	var from := Vector3.ZERO
	var progress := 0.0
	var lift := 0.0
	var last := Vector3.INF
	## The same in the world, and how fast the clip moves the sole over the ground.
	var last_sole := Vector3.INF
	## Height of the land under the foot over the body's own ground.
	var land := 0.0
	## Drawn relief over that land, what was found last and where.
	var relief := 0.0
	var found := 0.0
	var read_at := Vector2.INF
	var read_ago := 0.0


## Metres from the camera within which the feet are cared for.
@export var reach_of_view := 45.0

## Set by the animator: the clip on is a walk or a run at the body's pace.
var in_gait := false
## Seconds of a step under the body when it does not walk.
var step_time := STEP_TIME
## Off while the creature is not on the ground (on a bough, in a leap).
var grounded := true

var legs: Array[Leg] = []

var _body: Node3D
var _hips := -1
var _still := 0.0
var _gait_time := 0.0
var _rest_height := 0.0
var _last_origin := Vector3.INF
var _velocity := Vector3.ZERO
var _trunk_relief := 0.0


## Finds the legs of `body`, the node that moves with its origin on the ground. False when the
## skeleton has none the pipeline knows.
func configure(body: Node3D, skeleton: Skeleton3D) -> bool:
	_body = body
	_hips = skeleton.find_bone("hips")
	for side: String in [".L", ".R"]:
		_add(skeleton, "hind_upper", "hind_lower", "hind_foot", "hind_toe", side)
		_add(skeleton, "front_upper", "front_lower", "front_foot", "front_toe", side)
		_add(skeleton, "thigh", "shin", "foot", "toe", side)
	return not legs.is_empty()


func _add(
	skeleton: Skeleton3D, upper: String, lower: String, foot: String, toe: String, side: String
) -> void:
	var leg := Leg.new()
	leg.upper = skeleton.find_bone(upper + side)
	leg.lower = skeleton.find_bone(lower + side)
	leg.foot = skeleton.find_bone(foot + side)
	if leg.upper < 0 or leg.lower < 0 or leg.foot < 0:
		return
	var tip := skeleton.find_bone(toe + side)
	leg.sole = tip if tip >= 0 else leg.foot
	leg.front = upper.begins_with("front")
	legs.append(leg)


## Forgets every foothold: after a jump of the body, or when the feet were not looked after.
func release() -> void:
	for leg in legs:
		leg.mode = Mode.FREE
		leg.offset = Vector3.ZERO
		leg.drift = Vector3.ZERO
		leg.lift = 0.0
		leg.last = Vector3.INF
		leg.last_sole = Vector3.INF
		leg.relief = 0.0
		leg.read_at = Vector2.INF
	_trunk_relief = 0.0
	_last_origin = Vector3.INF


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or _body == null or delta <= 0.0:
		return
	if not grounded or not _is_near():
		release()
		return
	var frame := _shown_at(skeleton)
	var ground := _shown_at(_body).origin
	if _last_origin != Vector3.INF and ground.distance_to(_last_origin) > 2.0:
		release()
	_still = _still + delta if ground.is_equal_approx(_last_origin) else 0.0
	_gait_time = _gait_time + delta if in_gait else 0.0
	_velocity = _pace_of(ground, delta)
	_last_origin = ground
	_measure(skeleton, frame)
	var aims: Array[Vector3] = []
	for leg in legs:
		var sole := frame * skeleton.get_bone_global_pose(leg.sole).origin
		_walk(leg, sole, ground.y, frame, delta)
		_feel_land(leg, sole + leg.offset, ground, frame.basis.z, delta)
		var shown := leg.offset + Vector3.UP * (leg.lift + leg.land + leg.relief)
		aims.append(frame * skeleton.get_bone_global_pose(leg.foot).origin + shown)
	_follow_relief(delta)
	_tilt_trunk(skeleton, frame)
	var to_skeleton := frame.affine_inverse()
	for i in legs.size():
		_reach(skeleton, legs[i], to_skeleton * aims[i])


## Where the engine draws `node` in this frame. One that is not interpolated must not be asked for
## its interpolated place: it answers with an old one.
static func _shown_at(node: Node3D) -> Transform3D:
	if node.is_physics_interpolated_and_enabled():
		return node.get_global_transform_interpolated()
	return node.global_transform


## How fast the body goes over the ground; one without physics is seen from its steps.
func _pace_of(ground: Vector3, delta: float) -> Vector3:
	var pace := Vector3.ZERO
	if _body is CharacterBody3D:
		pace = (_body as CharacterBody3D).velocity
	elif _last_origin != Vector3.INF:
		pace = (ground - _last_origin) / delta
	pace.y = 0.0
	return pace


func _is_near() -> bool:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return true
	var near := camera.global_position.distance_squared_to(_body.global_position)
	return near < reach_of_view * reach_of_view


## Length of the legs in the world and height of a sole at rest.
func _measure(skeleton: Skeleton3D, frame: Transform3D) -> void:
	var scale_now := frame.basis.get_scale().y
	_rest_height = INF
	for leg in legs:
		var a := skeleton.get_bone_global_rest(leg.upper).origin
		var b := skeleton.get_bone_global_rest(leg.lower).origin
		var c := skeleton.get_bone_global_rest(leg.foot).origin
		leg.length = (a.distance_to(b) + b.distance_to(c)) * scale_now
		_rest_height = minf(_rest_height, skeleton.get_bone_global_rest(leg.sole).origin.y)
	_rest_height *= scale_now


## Decides if the foot stands, swings or steps, and how far it is shown from the clip.
func _walk(leg: Leg, sole: Vector3, ground: float, frame: Transform3D, delta: float) -> void:
	var height := sole.y - ground - _rest_height
	var local := frame.affine_inverse() * sole
	var pace := 0.0
	if leg.last != Vector3.INF:
		pace = (frame.basis * (local - leg.last)).length() / delta / leg.length
	leg.last = local
	var leaving := _gait_time > GAIT_CATCHES_UP and _leaves(leg, sole, delta)
	leg.last_sole = sole
	var skids := not in_gait and pace > SKID
	var before := leg.offset
	match leg.mode:
		Mode.FREE:
			# Exact step of a critically damped spring.
			var pull := leg.drift + leg.offset * FORGET
			var fade := exp(-FORGET * delta)
			leg.offset = (leg.offset + pull * delta) * fade
			leg.drift = (leg.drift - pull * FORGET * delta) * fade
			var clear := maxf(CLEARANCE * leg.length - height, 0.0) if leaving else 0.0
			leg.lift = lerpf(leg.lift, clear, 1.0 - exp(-CLEARANCE_EASE * delta))
			if height < LAND * leg.length and not skids and not leaving:
				_plant(leg, sole)
			return
		Mode.PLANTED:
			leg.offset = leg.spot - sole
			leg.offset.y = 0.0
			leg.lift *= exp(-CLEARANCE_EASE * 2.0 * delta)
			var far := leg.offset.length() / leg.length
			if height > LEAVE * leg.length or skids:
				leg.mode = Mode.FREE
			elif in_gait:
				if leaving and far > LEAVING_FAR:
					leg.mode = Mode.FREE
				elif far > HOLD_IN_GAIT * 1.5 or (far > HOLD_IN_GAIT and _may_step(leg)):
					_step(leg)
			elif far > HOLD * 1.7 or (far > HOLD and _may_step(leg)):
				_step(leg)
			elif far > SETTLE and _still > SETTLE_AFTER and _may_step(leg):
				_step(leg)
		Mode.STEPPING:
			var time := STEP_TIME_IN_GAIT if in_gait else step_time
			leg.progress = minf(leg.progress + delta / time, 1.0)
			leg.offset = leg.from * (1.0 - smoothstep(0.0, 1.0, leg.progress))
			var high := clampf(leg.from.length() / (leg.length * HOLD), 0.45, 1.0)
			var rise := _rise(leg.progress) * leg.length * high
			leg.lift = maxf(leg.lift * exp(-CLEARANCE_EASE * delta), rise)
			if leg.progress >= 1.0:
				if height < LAND * leg.length and not leaving:
					_plant(leg, sole)
				else:
					leg.mode = Mode.FREE
	leg.drift = (leg.offset - before) / delta


## How high a stepping foot is, in legs, at each share of the step.
func _rise(progress: float) -> float:
	return sin(progress * PI) * STEP_LIFT


## True when the clip carries a low foot along with the body instead of letting it stand.
func _leaves(leg: Leg, sole: Vector3, delta: float) -> bool:
	if leg.last_sole == Vector3.INF:
		return false
	var moved := (sole - leg.last_sole) / delta
	return moved.dot(_velocity) > LEAVING * _velocity.length_squared()


func _plant(leg: Leg, sole: Vector3) -> void:
	leg.mode = Mode.PLANTED
	leg.spot = sole + leg.offset


func _step(leg: Leg) -> void:
	leg.mode = Mode.STEPPING
	leg.from = leg.offset
	leg.progress = 0.0


## Never both legs of a pair at once, nor both on one side.
func _may_step(leg: Leg) -> bool:
	var index := legs.find(leg)
	for i in legs.size():
		if i == index or legs[i].mode != Mode.STEPPING:
			continue
		# Legs are stored hind, front for the left side, then for the right.
		if legs.size() < 4 or i + index != 3:
			return false
	return true


## Looks for the land under the foot; the body itself stands on `ground`.
func _feel_land(leg: Leg, at: Vector3, ground: Vector3, front: Vector3, delta: float) -> void:
	var far := Vector2(at.x - ground.x, at.z - ground.z).length()
	var reach := leg.length * LAND_REACH + far * STEEPEST
	var top := Vector3(at.x, ground.y + reach, at.z)
	var query := PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * reach * 2.0)
	query.collision_mask = LAYER_WORLD
	if _body is CollisionObject3D:
		query.exclude = [(_body as CollisionObject3D).get_rid()]
	var hit := _body.get_world_3d().direct_space_state.intersect_ray(query)
	var wanted := 0.0
	if not hit.is_empty() and hit["collider"] is not CharacterBody3D:
		wanted = (hit["position"] as Vector3).y - ground.y
	leg.land = lerpf(leg.land, wanted, 1.0 - exp(-LAND_EASE * delta))
	_feel_relief(leg, at, hit, front, delta)


## The stones drawn over the land that `hit` found under the foot.
func _feel_relief(leg: Leg, at: Vector3, hit: Dictionary, front: Vector3, delta: float) -> void:
	var relief := 0.0
	if DrawnGround.holds(hit.get("collider")):
		leg.read_ago += delta
		relief = _relief_under(leg, Vector2(at.x, at.z), Vector2(front.x, front.z).normalized())
	elif leg.relief == 0.0:
		return
	leg.relief = lerpf(leg.relief, relief, 1.0 - exp(-RELIEF_EASE * delta))
	if relief == 0.0 and absf(leg.relief) < 0.0005:
		leg.relief = 0.0


func _relief_under(leg: Leg, spot: Vector2, way: Vector2) -> float:
	if leg.read_ago > RELIEF_KEPT or spot.distance_to(leg.read_at) > RELIEF_SAME:
		leg.read_at = spot
		leg.read_ago = 0.0
		leg.found = DrawnGround.rest(spot, way, clampf(leg.length * PAD, PAD_LEAST, PAD_MOST))
	return leg.found


## The trunk goes up and down with the relief under its feet: the lowest on two legs, so that both
## reach it, the mean on four.
func _follow_relief(delta: float) -> void:
	var lowest := INF
	var sum := 0.0
	for leg in legs:
		lowest = minf(lowest, leg.relief)
		sum += leg.relief
	var wanted := lowest if legs.size() < 4 else sum / legs.size()
	_trunk_relief = lerpf(_trunk_relief, wanted, 1.0 - exp(-TRUNK_EASE * delta))
	if wanted == 0.0 and absf(_trunk_relief) < 0.0005:
		_trunk_relief = 0.0


## The trunk sinks to its lowest foot on two legs; on four it leans along the slope.
func _tilt_trunk(skeleton: Skeleton3D, frame: Transform3D) -> void:
	if _hips < 0:
		return
	var pose := skeleton.get_bone_global_pose(_hips)
	var hips := frame * pose
	if legs.size() < 4:
		var lowest := INF
		for leg in legs:
			lowest = minf(lowest, leg.land)
		hips.origin.y += lowest + _trunk_relief
	else:
		var heights := {true: 0.0, false: 0.0}
		var middles := {true: Vector3.ZERO, false: Vector3.ZERO}
		for leg in legs:
			heights[leg.front] += leg.land * 0.5
			middles[leg.front] += frame * skeleton.get_bone_global_pose(leg.upper).origin * 0.5
		var length: Vector3 = middles[true] - middles[false]
		length.y = 0.0
		if length.length() < 0.05:
			return
		var angle := atan2(heights[true] - heights[false], length.length())
		var axis := length.normalized().cross(Vector3.UP).normalized()
		var tilt := Basis(axis, clampf(angle, -MAX_TILT, MAX_TILT))
		var up: Vector3 = Vector3.UP * (heights[false] + _trunk_relief)
		hips = Transform3D(tilt * hips.basis, hips.origin + up)
	skeleton.set_bone_global_pose(_hips, frame.affine_inverse() * hips)


## Bends the leg so that the foot is at `goal`, in the space of the skeleton. The foot keeps
## the turn the clip gave it.
func _reach(skeleton: Skeleton3D, leg: Leg, goal: Vector3) -> void:
	var a := skeleton.get_bone_global_pose(leg.upper)
	var b := skeleton.get_bone_global_pose(leg.lower)
	var c := skeleton.get_bone_global_pose(leg.foot)
	if goal.distance_squared_to(c.origin) < 1e-8:
		return
	var knee := bend(a.origin, b.origin, c.origin, goal)
	var end := knee + (goal - knee).normalized() * b.origin.distance_to(c.origin)
	a.basis = Basis(turn(b.origin - a.origin, knee - a.origin)) * a.basis
	b.basis = Basis(turn(c.origin - b.origin, end - knee)) * b.basis
	skeleton.set_bone_global_pose(leg.upper, a)
	skeleton.set_bone_global_pose(leg.lower, Transform3D(b.basis, knee))
	skeleton.set_bone_global_pose(leg.foot, Transform3D(c.basis, end))


## Where the knee goes when the foot moves from `foot` to `goal`: same bones, same side.
static func bend(hip: Vector3, knee: Vector3, foot: Vector3, goal: Vector3) -> Vector3:
	var thigh := hip.distance_to(knee)
	var shin := knee.distance_to(foot)
	var line := goal - hip
	var far := clampf(line.length(), absf(thigh - shin) * 1.001 + 1e-5, (thigh + shin) * 0.9995)
	var way := line.normalized()
	var old := (foot - hip).normalized()
	var side := (knee - hip) - old * (knee - hip).dot(old)
	side = turn(old, way) * side
	side -= way * side.dot(way)
	if side.length_squared() < 1e-10:
		return hip + way * thigh
	var along := (far * far + thigh * thigh - shin * shin) / (2.0 * far)
	return hip + way * along + side.normalized() * sqrt(maxf(thigh * thigh - along * along, 0.0))


static func turn(from: Vector3, to: Vector3) -> Quaternion:
	var a := from.normalized()
	var b := to.normalized()
	if a.dot(b) > 0.9999999 or a.is_zero_approx() or b.is_zero_approx():
		return Quaternion.IDENTITY
	return Quaternion(a, b)
