## Tracks the player's lock-on target.
##
## Candidates are Node3D in the "lock_on_target" group. A candidate may
## define `get_lock_on_point() -> Vector3` (e.g. a creature's chest) and
## `is_targetable() -> bool` (false once dead or catalogued).
class_name LockOn
extends Node

## Emitted when the target changes; `target` is null when lock-on ends.
signal target_changed(target: Node3D)
## Emitted when the locked part changes; `part` is null for the whole body.
signal part_changed(part: BreakablePart)

const GROUP := &"lock_on_target"

@export var lock_range: float = 18.0
@export var break_range: float = 24.0
## Node the distances are measured from (the player body).
@export var origin_node: Node3D

var target: Node3D = null
## Hurtbox of the locked part of `target`; null aims at the whole body.
var part: Hurtbox = null


func _physics_process(_delta: float) -> void:
	if target != null and not _is_valid(target, break_range):
		set_target(null)
	elif part != null and (not is_instance_valid(part) or _broken(part)):
		set_part(null)


## True while a target is held.
func is_locked() -> bool:
	return target != null


## Locks onto the best candidate in front of `view_dir`, or releases.
func toggle(view_dir: Vector3) -> void:
	if is_locked():
		set_target(null)
		return
	var candidates := _candidates()
	var index := LockOnTargeting.pick_best(_origin(), view_dir, _points(candidates), lock_range)
	set_target(candidates[index] if index >= 0 else null)


## Moves the lock right (1) or left (-1): first through the body and the
## standing parts of the current target, then on to the next target.
func cycle(direction: int) -> void:
	if not is_locked():
		return
	var spots: Array = [null]
	spots.append_array(parts_of(target))
	var spot := spots.find(part) + signi(direction)
	if spot >= 0 and spot < spots.size():
		set_part(spots[spot])
		return
	var candidates := _candidates()
	var current := candidates.find(target)
	var index := LockOnTargeting.pick_next(
		_origin(), _points(candidates), current, direction, lock_range
	)
	var next: Node3D = candidates[index] if index >= 0 else target
	set_target(next)
	# Arriving from the right starts on the last part, so the stick runs back.
	var arrived := parts_of(next)
	set_part(arrived.back() if direction < 0 and not arrived.is_empty() else null)


## The standing breakable parts of `node`, in scene order.
static func parts_of(node: Node3D) -> Array[Hurtbox]:
	var out: Array[Hurtbox] = []
	if node == null:
		return out
	for found in node.find_children("*", "Area3D", true, false):
		var box := found as Hurtbox
		if box != null and box.damageable is BreakablePart and not _broken(box):
			out.append(box)
	return out


## Locks one part of the current target (null: the body).
func set_part(value: Hurtbox) -> void:
	if value == part:
		return
	part = value
	part_changed.emit(locked_part())


## The locked part, or null.
func locked_part() -> BreakablePart:
	if part == null or not is_instance_valid(part):
		return null
	return part.damageable as BreakablePart


## Sets the target directly and notifies listeners.
func set_target(value: Node3D) -> void:
	if value == target:
		return
	set_part(null)
	target = value
	target_changed.emit(target)
	Events.lock_on_changed.emit(target)


## World point the camera and player should face.
func target_point() -> Vector3:
	if target == null:
		return Vector3.ZERO
	if part != null and is_instance_valid(part):
		var shape := part.find_children("*", "CollisionShape3D", false, false)
		return (
			(shape[0] as Node3D).global_position if not shape.is_empty() else part.global_position
		)
	return point_of(target)


## Lock-on point of any candidate.
static func point_of(node: Node3D) -> Vector3:
	if node.has_method("get_lock_on_point"):
		return node.get_lock_on_point()
	return node.global_position + Vector3.UP


static func _broken(box: Hurtbox) -> bool:
	var found := box.damageable as BreakablePart
	return found == null or found.is_broken()


func _candidates() -> Array[Node3D]:
	var out: Array[Node3D] = []
	for node in get_tree().get_nodes_in_group(GROUP):
		if node is Node3D and _is_valid(node, lock_range):
			out.append(node)
	return out


func _points(nodes: Array[Node3D]) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for node in nodes:
		out.append(point_of(node))
	return out


func _is_valid(node: Node3D, max_range: float) -> bool:
	if not is_instance_valid(node) or not node.is_inside_tree():
		return false
	if node.has_method("is_targetable") and not node.is_targetable():
		return false
	return _origin().distance_to(node.global_position) <= max_range


func _origin() -> Vector3:
	return origin_node.global_position if origin_node != null else Vector3.ZERO
