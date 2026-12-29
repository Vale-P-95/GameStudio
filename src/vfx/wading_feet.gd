## Watches the feet of who walks in the water: each foot that goes in throws water up and starts
## a ring, each one that comes out leaves a smaller one. Where the water is over the knees the
## feet no longer come out: there the legs push rings before them as they go.
class_name WadingFeet
extends Node

## A foot went under the surface at this speed (m/s), or came out of it.
signal broke_surface(at: Vector3, speed: float, is_going_in: bool)

## A foot is out, or in, when it is this far from the surface (m): between them nothing changes.
const CLEAR := 0.015
## Slower than this a foot slips in without a splash (m/s), and at this speed it throws the most.
const SPEEDS := Vector2(0.35, 4.5)
## Metres she goes between two rings of her legs, where the feet stay under.
const LEG_STRIDE := 0.55

var player: Player
## `func(at: Vector3) -> float`: height of the water over a spot, NAN where it is dry.
var surface: Callable
var splash: WaterSplash
var rings: WaterRippleField

var _skeleton: Skeleton3D
var _feet := PackedInt32Array()
var _last: Array[Vector3] = []
var _under: Array[bool] = []
var _walked := 0.0


## Finds the feet of `who`. They are read after the pose of the frame is done.
func watch(who: Player) -> void:
	player = who
	for node in who.find_children("*", "Skeleton3D", true, false):
		var skeleton := node as Skeleton3D
		# With the final Wren the old body is still there, hidden and still.
		if who.is_visible_in_tree() and not skeleton.is_visible_in_tree():
			continue
		_feet = FootContacts.feet_of(skeleton)
		if not _feet.is_empty():
			_skeleton = skeleton
			break
	_last.resize(_feet.size())
	_last.fill(Vector3.INF)
	_under.resize(_feet.size())
	_under.fill(false)


## How hard a foot at `speed` (m/s) strikes the water, 0 to 1.
static func strength_at(speed: float) -> float:
	return clampf(inverse_lerp(SPEEDS.x, SPEEDS.y, speed), 0.0, 1.0)


func _physics_process(delta: float) -> void:
	if _skeleton == null or not surface.is_valid():
		return
	for i in _feet.size():
		var at := _skeleton.global_transform * _skeleton.get_bone_global_pose(_feet[i]).origin
		step(i, at, delta)
	_push_with_the_legs(delta)


## Foot `i` is at `at` now.
func step(i: int, at: Vector3, delta: float) -> void:
	var before := _last[i]
	_last[i] = at
	var top: float = surface.call(at)
	if is_nan(top):
		_under[i] = false
		return
	var over := at.y - top
	# Put there, not walked there.
	if not before.is_finite() or before.distance_to(at) > 1.0 or delta <= 0.0:
		_under[i] = over < 0.0
		return
	if _under[i] == (over < 0.0) or absf(over) < CLEAR:
		return
	_under[i] = over < 0.0
	var going := (at - before) / delta
	var spot := Vector3(at.x, top, at.z)
	broke_surface.emit(spot, going.length(), _under[i])
	var hard := strength_at(going.length())
	if not _under[i]:
		hard *= 0.35
	if splash != null and hard > 0.0:
		splash.burst(spot, hard, going)
	if rings != null:
		rings.add(spot, 0.35 + hard * 0.9)


func _push_with_the_legs(delta: float) -> void:
	if player == null or rings == null or _under.has(false):
		_walked = 0.0
		return
	_walked += Vector2(player.velocity.x, player.velocity.z).length() * delta
	if _walked < LEG_STRIDE:
		return
	_walked = 0.0
	var at := player.global_position
	var top: float = surface.call(at)
	if not is_nan(top):
		rings.add(Vector3(at.x, top, at.z), 0.8)
