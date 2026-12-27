## Footfalls read from the pose itself: tells when a foot of a skeleton comes
## down, whatever clip, blend or speed is moving it. So steps stay on the beat
## of new animations with nothing to mark inside the clips.
class_name FootContacts
extends Node

## A foot came down.
signal planted
## The same footfall, with the place of the toes in the world and whose foot it is.
signal landed(at: Vector3, left: bool)

## Physics frames of history that give the low and high of each foot (1 s).
const WINDOW := 60
## Feet that move less than this (metres) are standing still.
const MIN_RANGE := 0.04
## A foot is lifted above this part of its range, and lands below this one.
const LIFT := 0.5
const PLANT := 0.25

## Seconds between two footfalls: feet that land together sound once.
var min_gap := 0.1

var _skeleton: Skeleton3D
var _body: Node3D
var _feet := PackedInt32Array()
var _history: Array[PackedFloat32Array] = []
var _lifted: Array[bool] = []
var _since := 1.0
## The foot of the last footfall, an index in `_feet`.
var _down := 0


## The bones that touch the ground: the toes, or the feet without toes.
static func feet_of(skeleton: Skeleton3D) -> PackedInt32Array:
	for wanted: String in ["toe", "foot"]:
		var found := PackedInt32Array()
		for bone in skeleton.get_bone_count():
			if skeleton.get_bone_name(bone).to_lower().contains(wanted):
				found.append(bone)
		if not found.is_empty():
			return found
	return PackedInt32Array()


## A watcher for the first skeleton under `root` that has feet, or null.
static func find_under(root: Node, body: Node3D) -> FootContacts:
	for node in root.find_children("*", "Skeleton3D", true, false):
		var skeleton := node as Skeleton3D
		if not feet_of(skeleton).is_empty():
			var out := FootContacts.new()
			out.setup(skeleton, body)
			return out
	return null


## Watches `skeleton`, with heights measured from `body`.
func setup(skeleton: Skeleton3D, body: Node3D) -> void:
	_skeleton = skeleton
	_body = body
	_feet = feet_of(skeleton)
	track(_feet.size())


## Starts the history of `count` feet afresh.
func track(count: int) -> void:
	_history.clear()
	_lifted.clear()
	for i in count:
		_history.append(PackedFloat32Array())
		_lifted.append(false)


func _physics_process(delta: float) -> void:
	if _skeleton == null:
		return
	var heights := PackedFloat32Array()
	var to_body := _body.global_transform.affine_inverse() * _skeleton.global_transform
	for bone in _feet:
		heights.append((to_body * _skeleton.get_bone_global_pose(bone).origin).y)
	if feed(heights, delta):
		planted.emit()
		var bone := _feet[_down]
		var at := _skeleton.global_transform * _skeleton.get_bone_global_pose(bone).origin
		landed.emit(at, is_left(_skeleton.get_bone_name(bone)))


## True for the bones of the left side: `toe.L`, `foot_l`, `LeftFoot`.
static func is_left(bone: String) -> bool:
	var said := bone.to_lower()
	return said.contains("left") or said.ends_with(".l") or said.ends_with("_l")


## Takes the height of every foot this frame; true when one just came down.
func feed(heights: PackedFloat32Array, delta: float) -> bool:
	_since += delta
	var down := false
	for i in heights.size():
		var past := _history[i]
		past.append(heights[i])
		if past.size() > WINDOW:
			past = past.slice(past.size() - WINDOW)
		_history[i] = past
		var low := heights[i]
		var high := heights[i]
		for h in past:
			low = minf(low, h)
			high = maxf(high, h)
		var span := high - low
		if span < MIN_RANGE:
			_lifted[i] = false
		elif heights[i] > low + span * LIFT:
			_lifted[i] = true
		elif _lifted[i] and heights[i] < low + span * PLANT:
			_lifted[i] = false
			down = true
			_down = i
	if down and _since >= min_gap:
		_since = 0.0
		return true
	return false
