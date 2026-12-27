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
## How quickly the hands go there and back (1/s): most of the way in 0.3 s.
const GLIDE := 12.0
## Farthest the trunk leans to help the arms (rad), and how soon it follows.
const LEAN := 0.45
const LEAN_EASE := 9.0
## Over the right shoulder and beside the leg, as shares of the body's height.
const OVER_SHOULDER := Vector3(-0.03, 0.046, -0.01)
## The clip steadies a load that lies higher: the right hand comes down to this one (heights).
const HAND_DOWN := 0.036
## The heave of Shoulder_Lift, in phases of that clip: the hands roll from the sides of the load
## to its front, it turns from across the body to along it, and the shoulder takes it.
const ROLL := Vector2(0.63, 0.84)
const SWING := Vector2(0.58, 0.86)
const LAND := Vector2(0.74, 0.90)
## From the middle of a load to the right fist that steadies it from the front (m).
const STEADY := Vector3(-0.06, -0.05, 0.215)
## Shoulder_Set is Shoulder_Lift backwards at its own pace: phase now, phase of the lift.
const DOWN: Array[Vector2] = [
	Vector2(0.0, 1.0),
	Vector2(0.15, 0.9),
	Vector2(0.64, 0.38),
	Vector2(0.72, 0.3),
	Vector2(1.0, 0.0)
]

var item: VillageItem
## How far the load is on its way up, as a phase of Shoulder_Lift: 1 is on the shoulder.
var heave := 1.0
## Where the thing in hand goes down, in the space of the world, and how near it is to it (0-1).
var goal := Transform3D.IDENTITY
var nearness := 0.0

var _bones: Dictionary[String, Array] = {}
var _spine: Array[int] = []
## How far each hand is moved to its work, and how far it should be.
var _shift: Dictionary[String, Vector3] = {"L": Vector3.ZERO, "R": Vector3.ZERO}
var _wanted: Dictionary[String, Vector3] = {"L": Vector3.ZERO, "R": Vector3.ZERO}
var _speeds: Dictionary[String, Vector3] = {}
## How each hand is moved from the clip onto the thing it holds: it comes and goes little by little.
var _grasp: Dictionary[String, Vector3] = {"L": Vector3.ZERO, "R": Vector3.ZERO}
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
	for side in _wanted:
		_wanted[side] = by.limit_length(MOST) if side in sides else Vector3.ZERO


## Lets the clip have the hands again.
func free_hands() -> void:
	for side in _wanted:
		_wanted[side] = Vector3.ZERO
	nearness = 0.0


## Follows `clip` at `phase` while it brings a load to the shoulder or down from it.
func follow_heave(clip: StringName, phase: float) -> void:
	heave = 1.0
	if clip == &"Shoulder_Lift":
		heave = phase
	elif clip == &"Shoulder_Set":
		for i in range(1, DOWN.size()):
			if phase <= DOWN[i].x:
				heave = remap(phase, DOWN[i - 1].x, DOWN[i].x, DOWN[i - 1].y, DOWN[i].y)
				return
		heave = 0.0


func _process_modification_with_delta(delta: float) -> void:
	var is_free := item == null and absf(_lean) < 0.001
	for side in _shift:
		_shift[side] = _glide(side, _shift[side], _wanted[side], delta)
		is_free = is_free and _shift[side] == Vector3.ZERO and _grasp[side] == Vector3.ZERO
	if is_free:
		_lean = 0.0
		return
	var skeleton := get_skeleton()
	var goals: Dictionary[String, Vector3] = {}
	for side: String in ["L", "R"]:
		# Both, always: the trunk that leans or comes back does not carry the hands with it.
		goals[side] = _wrist(skeleton, side) + _shift[side]
	var grasp: Dictionary[String, Vector3] = {}
	if item != null:
		_carry(skeleton, grasp, delta)
	for side in _grasp:
		var wanted: Vector3 = grasp.get(side, Vector3.ZERO)
		_grasp[side] = _glide(side + " grasp", _grasp[side], wanted, delta)
		goals[side] += _grasp[side]
	_help(skeleton, goals, delta)
	for side in goals:
		_reach(skeleton, _bones[side], goals[side])
	if _in_fist:
		_in_fist = false
		var hand := skeleton.get_bone_global_pose(_bones["R"][2]).orthonormalized()
		var body := skeleton.global_transform.orthonormalized()
		item.follow(body * hand * Villager.grip_place(), delta)


## From `now` to `wanted` without a jerk at either end; `key` keeps the speed of each thing.
func _glide(key: String, now: Vector3, wanted: Vector3, delta: float) -> Vector3:
	var gap := now - wanted
	var speed: Vector3 = _speeds.get(key, Vector3.ZERO)
	if gap.length() < 0.0004 and speed.length() < 0.01:
		_speeds[key] = Vector3.ZERO
		return wanted
	var push := (speed + gap * GLIDE) * delta
	var fades := exp(-GLIDE * delta)
	_speeds[key] = (speed - push * GLIDE) * fades
	return wanted + (gap + push) * fades


func _wrist(skeleton: Skeleton3D, side: String) -> Vector3:
	return skeleton.get_bone_global_pose(_bones[side][2]).origin


## The fist as the clip has it, moved towards the work.
func _fist(skeleton: Skeleton3D, side: String) -> Vector3:
	var fist := skeleton.get_bone_global_pose(_bones[side][2]) * Vector3(0.0, FIST, 0.0)
	return fist + _shift[side]


## Places the thing by the hands; `grasp` gets how far each hand has to go to be on it.
func _carry(skeleton: Skeleton3D, grasp: Dictionary[String, Vector3], delta: float) -> void:
	var grip := item.grip()
	var at := Vector3.ZERO
	var turned := Basis.IDENTITY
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
				grasp[side] = palm - fist
			at.y -= grip.y
		"shoulder":
			at = skeleton.get_bone_global_pose(_bones["R"][0]).origin
			at += OVER_SHOULDER * _height
			var landed := smoothstep(LAND.x, LAND.y, heave)
			at = _between_hands(skeleton, grip).lerp(at, landed)
			grasp["R"] = Vector3.DOWN * HAND_DOWN * _height * landed
			turned = Basis(Vector3.UP, PI * 0.5 * (1.0 - smoothstep(SWING.x, SWING.y, heave)))
		"side":
			at = _fist(skeleton, "R")
			at.y -= grip.y
	var place := body * Transform3D(turned, at)
	if nearness > 0.0:
		place = place.interpolate_with(goal, nearness)
	item.follow(place, delta)


## The foot of a load that the hands bring to the shoulder: held by its sides, then from ahead.
func _between_hands(skeleton: Skeleton3D, grip: Vector2) -> Vector3:
	var right := _fist(skeleton, "R")
	var middle := (_fist(skeleton, "L") + right) * 0.5
	var roll := smoothstep(ROLL.x, ROLL.y, heave)
	var ahead := right - STEADY * roll
	return middle.lerp(ahead, smoothstep(ROLL.x, LAND.x, heave)) - Vector3.UP * grip.y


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
