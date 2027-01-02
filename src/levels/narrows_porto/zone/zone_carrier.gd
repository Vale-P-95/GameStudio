## A platform that takes Wren from one stop to the other and back: the goods hoist of the sea cellar
## and the raft on its rope. She stands on it to travel; an empty one comes to the stop where she
## waits. It is tied at the first stop until she boards it there once: that opens the short way.
class_name ZoneCarrier
extends Node3D

signal arrived(at_far_end: bool)

const LAYER_WORLD := 1
const LAYER_PLAYER_BODY := 2
## Only bodies stop there: neither the camera nor her hands.
const LAYER_BODIES_ONLY := 1 << 2
const THICKNESS := 0.3
## Nearer than this to the way in the platform waits: the bar would come down on her (m).
const CLEAR_OF_BAR := 0.4
const WAITING_ROOM := Vector3(2.0, 2.0, 2.4)

## Side of the square platform (m).
@export var side := 3.0
## Seconds Wren stands on it before it leaves.
@export var dwell := 0.8
## Average speed of a trip (m/s).
@export var speed := 2.0

var near := Vector3.ZERO
var far := Vector3.ZERO
## False until Wren has boarded it once at the near stop.
var freed := false
## On the bed at low water: it does not leave.
var aground := false
## True while something else moves it (RaftFerry): it neither leaves nor stops by itself.
var driven := false

var _moving := false
var _along := 0.0
var _goal := 0.0
var _start := 0.0
var _elapsed := 0.0
var _dwelt := 0.0
## False from the start of a trip until Wren has stepped off.
var _armed := true
var _platform: AnimatableBody3D
var _drawn: MeshInstance3D
var _wait_near: Area3D
var _wait_far: Area3D
var _bar: CollisionShape3D
## Toward the way in of the upper stop, where the bar is.
var _bar_side := Vector3.ZERO
var _fence: AnimatableBody3D


## Raises it from an entry of "trasporti" in the layout, painted with `material`. Call once.
func build(spec: Dictionary, material: Material) -> void:
	name = spec["nome"]
	near = NarrowsPorto.point_of(spec["da"])
	far = NarrowsPorto.point_of(spec["a"])
	_platform = AnimatableBody3D.new()
	_platform.collision_layer = LAYER_WORLD
	_platform.position = near
	_platform.set_meta(&"floor", "wood")
	var deck := BoxMesh.new()
	deck.size = Vector3(side, THICKNESS, side)
	deck.material = material
	var drawn := MeshInstance3D.new()
	drawn.mesh = deck
	drawn.position.y = -THICKNESS * 0.5
	_drawn = drawn
	_platform.add_child(drawn)
	_platform.add_child(_box(deck.size, drawn.position))
	add_child(_platform)
	_wait_near = _waiting(near, spec["chiama_da"])
	_wait_far = _waiting(far, spec["chiama_a"])
	if absf(far.y - near.y) > 1.0:
		_guard_the_drop(spec["chiama_a"])


## Shows these in place of the plain deck: finished meshes whose origin is the middle of where she
## stands.
func wear(looks: Array) -> void:
	_drawn.visible = false
	for look: Node3D in looks:
		look.reparent(_platform, false)
		look.position = Vector3.ZERO
		look.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT


## Stops her, not the camera, at these boxes that travel with the platform; from the middle of where
## she stands.
func fence(boxes: Array[AABB]) -> void:
	_fence = AnimatableBody3D.new()
	_fence.name = "Fence"
	_fence.collision_layer = LAYER_BODIES_ONLY
	_fence.collision_mask = 0
	_fence.position = _platform.position
	for box in boxes:
		_fence.add_child(_box(box.size, box.get_center()))
	add_child(_fence)


## The middle of where she stands, as it is drawn between one tick and the next.
func place() -> Vector3:
	return to_local(_platform.get_global_transform_interpolated().origin)


## The same with how it leans.
func lies() -> Transform3D:
	return global_transform.affine_inverse() * _platform.get_global_transform_interpolated()


## The height of it.
func height() -> float:
	return place().y


## The water has brought its two stops to these heights (m); it goes up and down with them, and who
## stands on it too. Call from a physics tick.
func float_at(near_height: float, far_height: float) -> void:
	near.y = near_height
	far.y = far_height
	_platform.position = near.lerp(far, _along)
	if _fence != null:
		_fence.position = _platform.position


## Whoever drives it has put it there: the middle of where she stands, and how it leans. Call from a
## physics tick.
func lie_at(at: Transform3D, moves: bool) -> void:
	_platform.transform = at
	if _fence != null:
		_fence.transform = at
	_along = clampf((at.origin.x - near.x) / (far.x - near.x), 0.0, 1.0)
	_moving = moves


## It has been put somewhere else at once: nothing is drawn on the way there.
func jumped() -> void:
	_platform.reset_physics_interpolation()


## Hands it over to whoever drives it, or back: then it lies still at the nearer stop.
func drive(by_other: bool) -> void:
	driven = by_other
	_moving = false
	_along = roundf(_along)
	_platform.basis = Basis.IDENTITY
	if _fence != null:
		_fence.basis = Basis.IDENTITY


func is_moving() -> bool:
	return _moving


## True if `at`, in the world, stands on the platform.
func carries(at: Vector3) -> bool:
	var from := _platform.to_local(at)
	return (
		absf(from.x) < side * 0.5 and absf(from.z) < side * 0.5 and from.y > -0.3 and from.y < 2.0
	)


func _physics_process(delta: float) -> void:
	if driven:
		return
	if is_moving():
		_travel(delta)
		return
	if aground:
		_dwelt = 0.0
		return
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	var aboard := wren != null and carries(wren.global_position)
	if not aboard:
		_armed = true
		_dwelt = 0.0
		if freed and _along > 0.5 and _wait_near.has_overlapping_bodies():
			_leave(0.0)
		elif freed and _along < 0.5 and _wait_far.has_overlapping_bodies():
			_leave(1.0)
		return
	if not _armed:
		return
	if _is_under_the_bar(wren.global_position):
		_dwelt = 0.0
		return
	_dwelt += delta
	if _dwelt >= dwell:
		freed = true
		_armed = false
		_leave(1.0 - roundf(_along))


func _is_under_the_bar(at: Vector3) -> bool:
	return _along > 0.5 and _platform.to_local(at).dot(_bar_side) > side * 0.5 - CLEAR_OF_BAR


func _leave(goal: float) -> void:
	_start = _along
	_goal = goal
	_elapsed = 0.0
	_moving = true
	if _bar != null:
		_bar.set_deferred(&"disabled", false)


## The body moves, not a parent of it, so that it carries who stands on it.
func _travel(delta: float) -> void:
	_elapsed += delta
	var done := minf(_elapsed * speed / near.distance_to(far), 1.0)
	_along = _goal if done >= 1.0 else lerpf(_start, _goal, smoothstep(0.0, 1.0, done))
	_platform.position = near.lerp(far, _along)
	if _fence != null:
		_fence.position = _platform.position
	if done >= 1.0:
		_moving = false
		if _bar != null:
			_bar.set_deferred(&"disabled", _goal > 0.5)
		arrived.emit(_goal > 0.5)


## A bar across the way in of the upper stop, there while the platform is not.
func _guard_the_drop(way_in: Array) -> void:
	var out := Vector3(way_in[0], 0.0, way_in[1]).normalized()
	_bar_side = out
	var body := StaticBody3D.new()
	body.collision_layer = LAYER_WORLD
	body.position = far + out * (side * 0.5 + 0.15)
	var across := Vector3(out.z, 0.0, out.x).abs() * side
	_bar = _box(across + out.abs() * 0.1 + Vector3.UP * 1.4, Vector3.UP * 0.7)
	body.add_child(_bar)
	add_child(body)


func _waiting(stop: Vector3, way_in: Array) -> Area3D:
	var area := Area3D.new()
	area.collision_layer = 0
	area.collision_mask = LAYER_PLAYER_BODY
	area.monitorable = false
	area.position = stop + Vector3(way_in[0], 1.0, way_in[1])
	area.add_child(_box(WAITING_ROOM, Vector3.ZERO))
	add_child(area)
	return area


func _box(size: Vector3, at: Vector3) -> CollisionShape3D:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = at
	return shape
