## Brings the hands of a villager onto the real thing: the clip has them near it, for a body of
## another size and a table of another height, and this closes the gap. It also holds what is
## carried. After the clip and the feet, before the head.
class_name VillagerHands
extends SkeletonModifier3D

const ARMS := {
	"L": ["DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"],
	"R": ["DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R"],
}
const SPINE: Array[String] = ["DEF-spine.001", "DEF-spine.002", "DEF-spine.003"]
## From the wrist to the middle of the fist, along the hand (m, in the space of its bone).
const FIST := 0.085
## Farthest the hands are moved from where the clip has them (m).
const MOST := 0.4
## Seconds to bring the hands there and back.
const EASE := 0.3
## Farthest the trunk leans to help the arms (rad), and how soon it follows.
const LEAN := 0.45
const LEAN_EASE := 9.0
## Over the right shoulder and beside the leg, as shares of the body's height.
const OVER_SHOULDER := Vector3(-0.02, 0.085, -0.01)

var item: VillageItem

var _bones: Dictionary[String, Array] = {}
var _spine: Array[int] = []
var _shift := Vector3.ZERO
var _wanted := Vector3.ZERO
var _sides := ""
var _hold := 0.0
var _in_fist := false
var _lean := 0.0
var _height := 1.7


func configure(skeleton: Skeleton3D, height: float) -> void:
	_height = height
	for side: String in ARMS:
		_bones[side] = ARMS[side].map(skeleton.find_bone)
	for bone in SPINE:
		_spine.append(skeleton.find_bone(bone))


## Moves the hands `sides` ("L", "R" or "LR") by `by`, in the space of the villager.
func shift(by: Vector3, sides: String) -> void:
	_wanted = by.limit_length(MOST)
	if sides != "":
		_sides = sides


## Lets the clip have the hands again.
func free_hands() -> void:
	_wanted = Vector3.ZERO


func _process_modification_with_delta(delta: float) -> void:
	_shift = _shift.move_toward(_wanted, delta * MOST / EASE)
	_hold = move_toward(_hold, 1.0 if item != null else 0.0, delta / EASE)
	if _shift.is_zero_approx() and item == null and absf(_lean) < 0.001:
		_lean = 0.0
		return
	var skeleton := get_skeleton()
	var goals: Dictionary[String, Vector3] = {}
	if not _shift.is_zero_approx():
		for side in _sides:
			goals[side] = _wrist(skeleton, side) + _shift
	if item != null:
		_carry(skeleton, goals, delta)
	_help(skeleton, goals, delta)
	for side in goals:
		_reach(skeleton, _bones[side], goals[side])
	if _in_fist:
		_in_fist = false
		var hand := skeleton.get_bone_global_pose(_bones["R"][2]).orthonormalized()
		var body := skeleton.global_transform.orthonormalized()
		item.follow(body * hand * Villager.grip_place(), delta)


func _wrist(skeleton: Skeleton3D, side: String) -> Vector3:
	return skeleton.get_bone_global_pose(_bones[side][2]).origin


## The fist as the clip has it, moved towards the work.
func _fist(skeleton: Skeleton3D, side: String) -> Vector3:
	var fist := skeleton.get_bone_global_pose(_bones[side][2]) * Vector3(0.0, FIST, 0.0)
	return fist + (_shift if side in _sides else Vector3.ZERO)


## Places the thing by the hands, then the hands on the thing.
func _carry(skeleton: Skeleton3D, goals: Dictionary[String, Vector3], delta: float) -> void:
	var grip := item.grip()
	var at := Vector3.ZERO
	var body := skeleton.global_transform.orthonormalized()
	if item.hold() == "hand":
		# After the hands are where they go: the tool is as firm in the fist as the fingers.
		_in_fist = true
		return
	match item.hold():
		"belly":
			at = (_fist(skeleton, "L") + _fist(skeleton, "R")) * 0.5
			at.x = 0.0
			for side: String in ["L", "R"]:
				var out := 1.0 if side == "L" else -1.0
				var fist := _fist(skeleton, side)
				var palm := at + Vector3(out * grip.x, 0.0, 0.0)
				goals[side] = goals.get(side, _wrist(skeleton, side)) + (palm - fist) * _hold
			at.y -= grip.y
		"shoulder":
			at = skeleton.get_bone_global_pose(_bones["R"][0]).origin
			at += OVER_SHOULDER * _height
		"side":
			at = _fist(skeleton, "R")
			at.y -= grip.y
	item.follow(body * Transform3D(Basis.IDENTITY, at), delta)


## Leans the trunk when the arms alone do not get there.
func _help(skeleton: Skeleton3D, goals: Dictionary[String, Vector3], delta: float) -> void:
	var missing := 0.0
	for side in goals:
		var shoulder := skeleton.get_bone_global_pose(_bones[side][0]).origin
		var elbow := skeleton.get_bone_global_pose(_bones[side][1]).origin
		var wrist := _wrist(skeleton, side)
		var arm := shoulder.distance_to(elbow) + elbow.distance_to(wrist)
		missing = maxf(missing, shoulder.distance_to(goals[side]) - arm * 0.97)
	var trunk := 0.24 * _height
	var wanted := clampf(missing / trunk, 0.0, LEAN)
	_lean = lerpf(_lean, wanted, 1.0 - exp(-LEAN_EASE * delta))
	if _lean < 0.001:
		return
	for bone in _spine:
		var pose := skeleton.get_bone_global_pose(bone)
		pose.basis = Basis(Vector3.RIGHT, _lean / _spine.size()) * pose.basis
		skeleton.set_bone_global_pose(bone, pose)


## Two bones to `goal`; the hand keeps the turn the clip gave it.
func _reach(skeleton: Skeleton3D, arm: Array, goal: Vector3) -> void:
	var a := skeleton.get_bone_global_pose(arm[0])
	var b := skeleton.get_bone_global_pose(arm[1])
	var c := skeleton.get_bone_global_pose(arm[2])
	if goal.distance_squared_to(c.origin) < 1e-8:
		return
	var elbow := CreatureFooting.bend(a.origin, b.origin, c.origin, goal)
	var end := elbow + (goal - elbow).normalized() * b.origin.distance_to(c.origin)
	a.basis = Basis(CreatureFooting.turn(b.origin - a.origin, elbow - a.origin)) * a.basis
	b.basis = Basis(CreatureFooting.turn(c.origin - b.origin, end - elbow)) * b.basis
	skeleton.set_bone_global_pose(arm[0], a)
	skeleton.set_bone_global_pose(arm[1], Transform3D(b.basis, elbow))
	skeleton.set_bone_global_pose(arm[2], Transform3D(c.basis, end))
