## Watches the feet of who walks, for a ground that gives way: says where each foot comes to rest
## and when it leaves, whatever clip or speed is moving it.
class_name TreadingFeet
extends Node

## Foot `i` stands at `at` (the middle of the sole, on the ground), toes along `way` (x, z). `fell`
## is how fast the body came down (m/s).
signal stood(i: int, at: Vector3, way: Vector2, fell: float)
## Foot `i` leaves, moving at `going` (m/s).
signal left(i: int, at: Vector3, going: Vector3)

const SIDES: Array[String] = ["L", "R"]
## Ankle or toes this near to where they rest stand on the ground; farther than this they left (m).
const DOWN := 0.035
const UP := 0.06
## A foot that stands moves slower than this (m/s), or than this share of the body.
const STILL := 0.7
const STILL_SHARE := 0.4
## From the ankle to the middle of the sole (m).
const SOLE_AHEAD := 0.035
## A foot that touches is put down when heel and toes both are, or after this long (s): before that
## it is still rolling.
const ROLLS := 0.06
## Seconds the speed of a fall is remembered.
const FALL_KEPT := 0.15

var body: CharacterBody3D

var _skeleton: Skeleton3D
var _bones: Array[Vector2i] = []
## Height of ankle and toes over the sole when they rest (m).
var _rest: Array[Vector2] = []
var _last: Array[Vector3] = []
var _stands: Array[bool] = []
var _touched: Array[float] = []
var _fell := 0.0
var _fell_ago := 1.0


## Finds the feet of `who`.
func watch(who: CharacterBody3D) -> void:
	body = who
	_skeleton = null
	_bones.clear()
	_rest.clear()
	for node in who.find_children("*", "Skeleton3D", true, false):
		var skeleton := node as Skeleton3D
		# With the final Wren the old body may still be there, hidden and still.
		if skeleton.find_bone("DEF-foot.L") < 0:
			continue
		if who.is_visible_in_tree() and not skeleton.is_visible_in_tree():
			continue
		_skeleton = skeleton
		break
	if _skeleton == null:
		return
	for side in SIDES:
		var foot := _skeleton.find_bone("DEF-foot." + side)
		var toe := _skeleton.find_bone("DEF-toe." + side)
		_bones.append(Vector2i(foot, toe))
		_rest.append(
			Vector2(
				_skeleton.get_bone_global_rest(foot).origin.y,
				_skeleton.get_bone_global_rest(toe).origin.y
			)
		)
	_last.resize(SIDES.size())
	_last.fill(Vector3.INF)
	_stands.resize(SIDES.size())
	_stands.fill(false)
	_touched.resize(SIDES.size())
	_touched.fill(0.0)


## What sets these feet on the ground, or null.
func planter() -> FootPlanter:
	if _skeleton == null:
		return null
	for child in _skeleton.get_children():
		if child is FootPlanter:
			return child
	return null


## Whether a foot stands, from how high ankle and toes are over where they rest (m) and from its
## speed on the ground (m/s). Pure.
static func stands(lift: Vector2, speed: float, body_speed: float, was: bool) -> bool:
	var most := maxf(STILL, body_speed * STILL_SHARE)
	var low := minf(lift.x, lift.y)
	return low < UP and speed < most * 1.6 if was else low < DOWN and speed < most


func _physics_process(delta: float) -> void:
	if _skeleton == null or not is_instance_valid(body) or delta <= 0.0:
		return
	_fell_ago += delta
	if body.velocity.y < -1.0:
		_fell = -body.velocity.y
		_fell_ago = 0.0
	var space := _skeleton.global_transform
	var pace := Vector2(body.velocity.x, body.velocity.z).length()
	for i in _bones.size():
		var ankle := space * _skeleton.get_bone_global_pose(_bones[i].x).origin
		var toe := space * _skeleton.get_bone_global_pose(_bones[i].y).origin
		var before := _last[i]
		_last[i] = toe
		if not before.is_finite() or before.distance_to(toe) > 1.0:
			continue
		var going := (toe - before) / delta
		var ground := space.origin.y
		var lift := Vector2(ankle.y - ground, toe.y - ground) - _rest[i]
		var now := (
			body.is_on_floor()
			and stands(lift, Vector2(going.x, going.z).length(), pace, _stands[i])
		)
		if now and not _stands[i]:
			_touched[i] += delta
			now = maxf(lift.x, lift.y) < DOWN or _touched[i] >= ROLLS
		else:
			_touched[i] = 0.0
		if now == _stands[i]:
			continue
		_stands[i] = now
		var way := Vector2(toe.x - ankle.x, toe.z - ankle.z).normalized()
		if now:
			var middle := Vector2(ankle.x, ankle.z) + way * SOLE_AHEAD
			stood.emit(
				i,
				Vector3(middle.x, body.global_position.y, middle.y),
				way,
				_fell if _fell_ago < FALL_KEPT else 0.0
			)
		else:
			left.emit(i, toe, going)
