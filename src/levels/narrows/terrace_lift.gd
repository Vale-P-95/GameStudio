## The goods hoist of the Narrows terraces, which Wren can ride
## (design/levels/narrows/gen_terraces.py, LIFT). She stands on it to travel; a
## call area beside each stop brings an idle platform to her level.
class_name TerraceLift
extends Node3D

const LAYER_PLAYER_BODY := 2
const PIECE := "coast_terrace_lift_deck"

## Side of the square platform and thickness of its floor, in metres.
const SIDE := 3.0
const FLOOR_THICKNESS := 0.25
const RAIL_HEIGHT := 0.95
const RAIL_THICKNESS := 0.12
## The rails run along the north and south edges, this far from the middle.
const RAIL_AT := 1.4
## Raise of the lower stop, so the deck does not fight with the ground.
const LIP := 0.02

## Seconds Wren stands on the deck before it leaves.
const DWELL := 0.8
## Average speed of a trip, in metres per second.
const SPEED := 2.0

const ROPE_AT := 1.28
## Height of the rope tops above the lower stop: just under the pulleys of the
## hoist frame (coast_terraces.py, terrace_hoist).
const ROPE_TOP := 8.9
const ROPE_RADIUS := 0.03
const ROPE_COLOR := Color(0.36, 0.27, 0.17)

## Level of the deck's top surface, in this node's space.
var height: float = 0.0

var _low: float = 0.0
var _high: float = 0.0
var _from: float = 0.0
var _to: float = 0.0
var _elapsed: float = 0.0
var _moving: bool = false
## False from the start of a trip until Wren has stepped off.
var _armed: bool = true
var _dwelt: float = 0.0

var _platform: AnimatableBody3D
var _call_low: Area3D
var _call_high: Area3D
var _ropes: Array[MeshInstance3D] = []


## Raises the hoist from `spec`: {"x", "z", "low", "high"} in metres. Call once.
func build(spec: Dictionary) -> void:
	position = Vector3(float(spec["x"]), 0.0, float(spec["z"]))
	_low = float(spec["low"]) + LIP
	_high = float(spec["high"])
	height = _low
	_build_platform()
	# West of the deck below; east above, where the gangway starts.
	_call_low = _build_call(&"CallLow", Vector3(-2.5, _low + 1.0, 0.0))
	_call_high = _build_call(&"CallHigh", Vector3(2.5, _high + 1.0, 0.0))
	_build_ropes()


func _physics_process(delta: float) -> void:
	if _platform == null:
		return
	var rider := false
	var under := false
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero != null:
		var at := to_local(hero.global_position)
		rider = is_aboard(at)
		under = is_under(at)
	step(delta, rider, _holds_hero(_call_low), _holds_hero(_call_high), under)
	_place()


## One tick of the hoist's mind, free of physics: moves `height`.
## `blocked` holds a descending deck while someone is beneath it.
func step(
	delta: float, rider_on: bool, waiting_low: bool, waiting_high: bool, blocked: bool = false
) -> void:
	if _moving:
		if not (blocked and _to < _from):
			_travel(delta)
		return
	if rider_on:
		if not _armed:
			return
		_dwelt += delta
		if _dwelt >= DWELL:
			_leave(_high if is_equal_approx(height, _low) else _low)
			_armed = false
		return
	_armed = true
	_dwelt = 0.0
	if waiting_low and not is_equal_approx(height, _low):
		_leave(_low)
	elif waiting_high and not is_equal_approx(height, _high):
		_leave(_high)


## True while a trip is under way.
func is_moving() -> bool:
	return _moving


## True if a point in this node's space stands on the deck (a jump included).
func is_aboard(at: Vector3) -> bool:
	var above := at.y - height
	return _within_deck(at) and above > -0.3 and above < 2.0


## True if a point in this node's space is beneath the deck.
func is_under(at: Vector3) -> bool:
	return _within_deck(at) and at.y - height <= -0.3


func _within_deck(at: Vector3) -> bool:
	return absf(at.x) <= SIDE * 0.5 and absf(at.z) <= SIDE * 0.5


func _leave(to: float) -> void:
	_from = height
	_to = to
	_elapsed = 0.0
	_dwelt = 0.0
	_moving = true


func _travel(delta: float) -> void:
	_elapsed += delta
	var duration := maxf(absf(_to - _from) / SPEED, 0.001)
	var done := minf(_elapsed / duration, 1.0)
	height = lerpf(_from, _to, smoothstep(0.0, 1.0, done))
	if done >= 1.0:
		height = _to
		_moving = false


## Moves the body itself, not a parent of it, so that it carries its rider.
func _place() -> void:
	if is_equal_approx(_platform.position.y, height):
		return
	_platform.position.y = height
	_stretch_ropes()


func _holds_hero(area: Area3D) -> bool:
	for body in area.get_overlapping_bodies():
		if body.is_in_group(&"player"):
			return true
	return false


func _build_platform() -> void:
	_platform = AnimatableBody3D.new()
	_platform.name = "Platform"
	_platform.collision_layer = ObjectPlacer.LAYER_WORLD
	_platform.position.y = height
	_add_box(
		_platform, Vector3(SIDE, FLOOR_THICKNESS, SIDE), Vector3(0.0, -FLOOR_THICKNESS * 0.5, 0.0)
	)
	var rail := Vector3(SIDE - 0.2, RAIL_HEIGHT, RAIL_THICKNESS)
	for side: float in [-1.0, 1.0]:
		_add_box(_platform, rail, Vector3(0.0, RAIL_HEIGHT * 0.5, side * RAIL_AT))
	var deck := MeshInstance3D.new()
	deck.name = "Deck"
	deck.mesh = KitLibrary.mesh(PIECE, 0)
	_platform.add_child(deck)
	add_child(_platform)


func _build_call(label: StringName, at: Vector3) -> Area3D:
	var area := Area3D.new()
	area.name = label
	area.position = at
	area.collision_layer = 0
	area.collision_mask = LAYER_PLAYER_BODY
	area.monitorable = false
	_add_box(area, Vector3(1.8, 2.0, 2.4), Vector3.ZERO)
	add_child(area)
	return area


func _add_box(host: CollisionObject3D, size: Vector3, at: Vector3) -> void:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = at
	host.add_child(shape)


func _build_ropes() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = ROPE_COLOR
	material.roughness = 1.0
	# One metre long, stretched by its node.
	var strand := CylinderMesh.new()
	strand.top_radius = ROPE_RADIUS
	strand.bottom_radius = ROPE_RADIUS
	strand.height = 1.0
	strand.radial_segments = 6
	strand.rings = 0
	strand.material = material
	for x: float in [-ROPE_AT, ROPE_AT]:
		for z: float in [-ROPE_AT, ROPE_AT]:
			var rope := MeshInstance3D.new()
			rope.name = "Rope%d" % _ropes.size()
			rope.mesh = strand
			rope.position = Vector3(x, 0.0, z)
			add_child(rope)
			_ropes.append(rope)
	_stretch_ropes()


func _stretch_ropes() -> void:
	var top := _low - LIP + ROPE_TOP
	var length := maxf(top - height, 0.01)
	for rope in _ropes:
		rope.scale.y = length
		rope.position.y = height + length * 0.5
