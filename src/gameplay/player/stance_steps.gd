## Takes the feet of the realistic Wren to a stance one at a time. A blow, a walk or a run ends with
## the feet somewhere else: blending the two poses would drag both along the ground, so here each
## foot stays where it is, then lifts and steps to its place.
##
## Add it to the Skeleton3D after the inertial blend and before the FootPlanter.
class_name StanceSteps
extends SkeletonModifier3D


class Foot:
	extends RefCounted
	var thigh: int
	var shin: int
	var foot: int
	## Where it was, in the world, and where the stance wants it, in the space of the model.
	var from: Transform3D
	var goal: Transform3D
	var starts := 0.0
	var lasts := 0.0
	var lift := 0.0


const SIDES: Array[String] = ["L", "R"]
## Seconds of a step: so many, and so many more for each metre.
const STEP_TIME := 0.18
const STEP_TIME_PER_METRE := 0.35
## The second foot leaves when the first has done this share of its step.
const OVERLAP := 0.85
## Height of a step: so much of its length, between these two (m).
const LIFT_SHARE := 0.2
const LIFT_LEAST := 0.025
const LIFT_MOST := 0.075
## Nearer than this (m) a foot only settles.
const SAME_PLACE := 0.03
## Over its place by this (m) a foot is already in the air, and goes first.
const IN_THE_AIR := 0.03
## Seconds to give the legs back to the clip when something else begins.
const LET_GO := 0.12
## Seconds after the last step in which the blend of the pose may still be at work.
const HOLD := 0.3

var _feet: Array[Foot] = []
var _goals: Array[Transform3D] = []
var _asked := false
var _time := -1.0
var _ends := 0.0
var _weight := 0.0


## Starts stepping to the feet of a stance: [param goals] are left and right, in the space of
## the model.
func begin(goals: Array[Transform3D]) -> void:
	_goals = goals
	_asked = true


## Gives the legs back.
func stop() -> void:
	_asked = false
	_time = -1.0


func is_stepping() -> bool:
	return _asked or _time >= 0.0 and _time < _ends


## Seconds of a step of `metres`. Pure.
static func step_time(metres: float) -> float:
	return STEP_TIME + STEP_TIME_PER_METRE * metres if metres > SAME_PLACE else STEP_TIME


## Height over the ground at `part` (0 to 1) of a step of `metres`. Pure.
static func step_lift(metres: float, part: float) -> float:
	if metres <= SAME_PLACE:
		return 0.0
	return clampf(metres * LIFT_SHARE, LIFT_LEAST, LIFT_MOST) * sin(PI * clampf(part, 0.0, 1.0))


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or not _asked and _time < 0.0 and _weight <= 0.0:
		return
	if _asked:
		_plan(skeleton)
	if _time >= 0.0:
		_time += delta
		_weight = 1.0
		if _time > _ends + HOLD:
			_time = -1.0
			_weight = 0.0
			return
	else:
		_weight = move_toward(_weight, 0.0, delta / LET_GO)
	for foot in _feet:
		_pose(skeleton, foot, _time if _time >= 0.0 else _ends)


func _plan(skeleton: Skeleton3D) -> void:
	_asked = false
	if _feet.is_empty():
		for side in SIDES:
			var found := Foot.new()
			found.thigh = skeleton.find_bone("DEF-thigh." + side)
			found.shin = skeleton.find_bone("DEF-shin." + side)
			found.foot = skeleton.find_bone("DEF-foot." + side)
			_feet.append(found)
	var ways: Array[float] = []
	for i in _feet.size():
		var foot := _feet[i]
		foot.from = skeleton.global_transform * skeleton.get_bone_global_pose(foot.foot)
		foot.goal = _goals[i]
		var way := skeleton.global_transform * foot.goal.origin - foot.from.origin
		ways.append(Vector2(way.x, way.z).length())
		foot.lift = ways[i]
		foot.lasts = step_time(ways[i])
	# The one in the air comes down first; with both down, the one that has further to go.
	var left_up := _feet[0].from.origin.y - (skeleton.global_transform * _goals[0].origin).y
	var right_up := _feet[1].from.origin.y - (skeleton.global_transform * _goals[1].origin).y
	var first := 0 if ways[0] > ways[1] else 1
	if maxf(left_up, right_up) > IN_THE_AIR:
		first = 0 if left_up > right_up else 1
	_feet[first].starts = 0.0
	_feet[1 - first].starts = _feet[first].lasts * OVERLAP
	_ends = _feet[1 - first].starts + _feet[1 - first].lasts
	_time = 0.0


func _pose(skeleton: Skeleton3D, foot: Foot, second: float) -> void:
	var part := clampf((second - foot.starts) / foot.lasts, 0.0, 1.0)
	var share := smoothstep(0.0, 1.0, part)
	var goal := skeleton.global_transform * foot.goal
	var at := foot.from.interpolate_with(goal, share)
	at.origin.y += step_lift(foot.lift, part)
	at = skeleton.global_transform.affine_inverse() * at
	var now := skeleton.get_bone_global_pose(foot.foot)
	at = now.interpolate_with(at, smoothstep(0.0, 1.0, _weight))
	var hip := skeleton.get_bone_global_pose(foot.thigh)
	var knee := skeleton.get_bone_global_pose(foot.shin)
	# The skeleton faces +Z.
	var solved := FootPlanter.solve_leg(
		hip.origin, knee.origin, now.origin, at.origin, Vector3.BACK
	)
	_turn_to(skeleton, foot.thigh, knee.origin, solved[0])
	_turn_to(skeleton, foot.shin, skeleton.get_bone_global_pose(foot.foot).origin, solved[1])
	var ankle := skeleton.get_bone_global_pose(foot.foot).origin
	skeleton.set_bone_global_pose(foot.foot, Transform3D(at.basis, ankle))


## Turns a bone so that what it carries at `from` goes to `to`.
static func _turn_to(skeleton: Skeleton3D, bone: int, from: Vector3, to: Vector3) -> void:
	var pose := skeleton.get_bone_global_pose(bone)
	var turn := Quaternion((from - pose.origin).normalized(), (to - pose.origin).normalized())
	skeleton.set_bone_global_pose(bone, Transform3D(Basis(turn) * pose.basis, pose.origin))
