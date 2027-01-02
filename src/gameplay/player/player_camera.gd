## Drives a THIRD_PERSON PhantomCamera3D from mouse and right stick, and
## swings it toward the lock-on target while one is held.
##
## The addon only puts the camera where it is told: the point it hangs from is smoothed here, and
## its distance comes from CameraArm, which foresees walls instead of jumping in front of them.
class_name PlayerCamera
extends Node

## Seconds in which a wall takes the room over her shoulder, and gives it back.
const ROOM_TAKEN := 0.09
const ROOM_GIVEN := 0.45
## Seconds in which the follow gets tighter or looser as the camera comes near or goes away.
const LOOSE_TIME := 0.2
## Physics ticks in which the view follows Wren exactly after a snap: her interpolated place is
## still the old one in the first of them.
const SNAP_TICKS := 3
## Farther than this in one frame she has been moved, not walked: the view goes with her (m).
const MOVED := 3.0
## Height over the feet that is always inside her body, from which the pivot is reached (m).
const CHEST := 0.9
## With the camera nearer than this the view follows her more tightly (m).
const LOOSE_FROM := 3.0
## How much more room the other side of her head must give before the view goes there (m).
const SIDE_GAIN := 0.6
## The room behind her is asked this much ahead too, to be over her head in time (s).
const CLOSE_AHEAD := 0.3
## How much higher the view passes when it changes side (m).
const OVER_HEAD := 0.2
## Looking up beside the water brings the camera this near, and no nearer (m); the rest is a limit
## to how far up it looks, which comes and goes in WATER_TIME seconds.
const WATER_NEAR := 2.4
const WATER_TIME := 0.12
## Lowest camera pivot over the feet of the player, under a low ceiling (m).
const MIN_PIVOT := 0.7

@export var pcam: PhantomCamera3D
@export var lock_on: LockOn
@export var mouse_sensitivity: float = 0.0025
@export var stick_sensitivity: float = 3.0
@export var min_pitch_degrees: float = -60.0
@export var max_pitch_degrees: float = 35.0
## Pitch used while locked on, looking slightly down at the target.
@export var lock_pitch_degrees: float = -18.0
@export var lock_follow_speed: float = 8.0
## Extra field of view while sprinting, in degrees (piano, sezione camera).
@export var sprint_fov_kick: float = 6.0
## Degrees the view narrows during a page strike (mossa 19).
@export var focus_fov: float = 12.0
## Degrees the view narrows while aiming the sling (mossa 21).
@export var aim_fov: float = 15.0
@export_group("Locked on")
## Room between Wren and the line to the foe, which would stand behind her otherwise (m).
@export var lock_side := 0.9
## Most the view turns aside for that, with the foe very near (degrees).
@export var lock_side_most := 27.0
## Seconds to turn aside and back.
@export var lock_side_time := 0.3
## Room kept between the foe and the top of the view when a wall presses it down (degrees).
@export var lock_top := 10.0
@export_group("Sling aim")
## Camera distance over the shoulder while aiming (piano animazioni, PR 5).
@export var aim_spring_length: float = 2.2
## Shoulder offset while aiming, in the camera's frame (x = right).
@export var aim_shoulder := Vector3(0.6, 0.15, 0.0)
## Seconds to move into and out of the wider view of a large creature.
@export var giant_blend_time: float = 0.6
## Seconds to move into and out of the aim view.
@export var aim_blend_time: float = 0.2
## Mouse and stick sensitivity scale while aiming.
@export var aim_sensitivity: float = 0.6
## How much the stick slows over a target at full aim help, 0 to 1.
@export var aim_pull_slowdown: float = 0.5
## Metres the aim ray reaches.
@export var aim_range: float = 60.0
## World (1) and creature hurtboxes (5).
@export_flags_3d_physics var aim_mask: int = 1 | 16
@export_group("Follow")
## How much lower the view goes when she keeps low (m).
@export var crouch_drop := 0.35
## Seconds the view takes to follow her steps, on the flat and in height: stairs are not blows.
@export var follow_time := 0.1
@export var follow_time_up := 0.16
## World layers that stop the camera.
@export_flags_3d_physics var wall_mask := 129
## Height kept over the water while she looks up from it (m).
@export var water_gap := 0.2
## Seconds to go from a view to another (`use_view`).
@export var view_time := 0.35
@export_group("Close to a wall")
## With less room than this behind her the view starts to move beside her head (m).
@export var close_from := 1.9
## With less room than this it is all the way there (m).
@export var close_to := 0.9
## Where the view goes then: a little beside her head and over it (x = side, y = up).
@export var close_shoulder := Vector3(0.34, 0.5, 0.0)
## How much it looks down from there, less when she looks up on purpose (degrees).
@export var close_tilt := 24.0
## She would sink under the lower edge: the view is this much wider (degrees).
@export var close_fov := 14.0
## Locked on a foe it goes over her head only by this share of `close_shoulder`.
@export_range(0.0, 1.0) var close_lock_height := 0.7
## Seconds to go there and back.
@export var close_time := 0.35
@export_group("Closed places")
## Longest camera distance under a roof with walls around (m).
@export var shelter_spring := 2.4
## Room left between the camera pivot and the ceiling or beam over it (m).
@export var shelter_head_room := 0.35
## Seconds to come close on entering and to pull back on leaving.
@export var shelter_blend_time := 0.35

## Set by the player each frame: true while sprinting.
var sprinting := false
## Set by the player while aiming the sling.
var aiming := false

## Longest camera distance allowed now; the rooms of the houses lower it.
var spring_limit := INF
## Highest the camera pivot may go (world height); the ceiling of a room lowers it.
var ceiling := INF
## True in a dungeon that has the walls as they are drawn (CameraWalls); the rooms need not say it.
var drawn_walls := false

## 0 = normal view, 1 = pulled back for the large creature in `_giant`.
var giant_blend := 0.0
## 0 = normal view, 1 = over the shoulder.
var aim_blend := 0.0
## Nodes the aim ray ignores.
var aim_exclude: Array[RID] = []
var yaw := 0.0
var pitch := deg_to_rad(-20.0)
## 0 = in the open, 1 = in a closed place.
var shelter_blend := 0.0

## Height of the water over a world position, NAN where there is none; set by the level.
var water := Callable()

var _arm := CameraArm.new()
## The point the camera hangs from, smoothed, and its speed.
var _hold := Vector3.INF
var _hold_speed := Vector3.ZERO
var _last_feet := Vector3.INF
var _wanted := 5.0
var _offset := Vector3.ZERO
var _roof := INF
## 0 = behind her, 1 = beside her head, because there is no room behind.
var _close_blend := 0.0
## Side of her head the view is on (1 right, -1 left), and the one it goes to.
var _close_side := 1.0
var _close_to_side := 1.0
## Speed of the two above: of the blend (x) and of the side (y).
var _close_speed := Vector2.ZERO
## Highest pitch (x) and share of the distance (y) the water allows, and their speeds.
var _water_view := Vector2(PI, 1.0)
var _water_speed := Vector2.ZERO
var _shelter_ceiling := INF
var _giant: CreatureData
var _base_fov := 75.0
var _focus_left := 0.0
## How loosely the view follows her now (1 = with all its lag).
var _loose := 1.0
## Room over her shoulder that the walls take away (m).
var _no_room := 0.0
var _no_room_speed := 0.0
## The view goes to its place at once in the next frame, and until this physics tick.
var _is_cut := false
var _cut_until := 0
## How much the view is turned aside while locked on (rad), and its speed.
var _lock_turn := Vector2.ZERO
## How much the foe holds the view up (0..1) and the lowest pitch that shows it, with their
## speeds.
var _lock_hold := Vector2.ZERO
var _lock_floor := Vector2.ZERO
## The last thing the player touched was the gamepad.
var _on_pad := false
var _base_spring := 5.0
var _base_offset := Vector3(0, 1.5, 0)
## Metres over her right shoulder in normal play.
var _base_side := 0.0
## The view asked for, null for the one of the scene, and the speeds on the way to it
## (distance, side, height, field of view).
var _view: CameraView
var _view_speed := Vector4.ZERO


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if pcam != null:
		_base_fov = pcam.fov
		_base_spring = pcam.spring_length
		_base_offset = pcam.follow_offset
		_wanted = _base_spring
		_offset = _base_offset
		# All that the addon did on its own is done here.
		pcam.follow_damping = false
		pcam.collision_mask = 0


## Stands behind her as `view` says from now on: gliding there, or at once.
func use_view(view: CameraView, at_once := false) -> void:
	_view = view
	_arm.through_doors = view != null
	_view_speed = Vector4.ZERO
	if at_once:
		_ease_view(0.0)
		pcam.fov = _base_fov


## Moves the distance, the side, the height and the width of the view toward the ones asked for.
func _ease_view(delta: float) -> void:
	if _view == null:
		return
	var body := pcam.follow_target as CharacterBody3D
	var speed := 0.0 if body == null else Vector2(body.velocity.x, body.velocity.z).length()
	var distance := _view.distance_at(speed, _room_across())
	# Pushed in by a wall she keeps her place in the picture.
	var near := distance if delta <= 0.0 else minf(distance, _arm.length)
	var screen := pcam.get_viewport().get_visible_rect().size
	var side := _view.side_at(speed, near, screen.x / maxf(screen.y, 1.0))
	var wren := body as Player
	var drop := crouch_drop if wren != null and wren.crouch.is_low else 0.0
	var goal := Vector4(distance, side, _view.height - drop, _view.fov_at(speed))
	var now := Vector4(_base_spring, _base_side, _base_offset.y, _base_fov)
	if delta <= 0.0:
		now = goal
	else:
		for i in 4:
			var moved := MovementMath.smooth_damp(now[i], goal[i], _view_speed[i], view_time, delta)
			now[i] = moved.x
			_view_speed[i] = moved.y
	_base_spring = now.x
	_base_side = now.y
	_base_offset.y = now.z
	_base_fov = now.w


## Metres from what is on her left to what is on her right, as the camera sees them; asked only
## by a view that comes nearer in a narrow place.
func _room_across() -> float:
	if _view.narrow_room <= 0.0:
		return INF
	var middle := pcam.follow_target.global_position + Vector3.UP * _view.height
	var reach := _view.narrow_room * CameraView.NARROW_FADE
	var aside := shoulder_offset(Vector3.RIGHT * reach, yaw)
	var query := PhysicsRayQueryParameters3D.create(middle, middle + aside, wall_mask)
	var body := pcam.follow_target as CollisionObject3D
	if body != null:
		query.exclude = [body.get_rid()]
	var space := pcam.get_world_3d().direct_space_state
	var room := 0.0
	for way: float in [1.0, -1.0]:
		query.to = middle + aside * way
		var hit := space.intersect_ray(query)
		room += reach if hit.is_empty() else middle.distance_to(hit["position"])
	return room


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadButton:
		_on_pad = true
	elif event is InputEventJoypadMotion:
		_on_pad = _on_pad or absf((event as InputEventJoypadMotion).axis_value) > 0.5
	elif event is InputEventKey or event is InputEventMouse:
		_on_pad = false


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var motion: InputEventMouseMotion = event
		if not _locked():
			var scale := lerpf(1.0, aim_sensitivity, aim_blend)
			var settings := GameSession.camera
			var turn := look_delta(
				motion.screen_relative,
				mouse_sensitivity * scale,
				settings.mouse_sensitivity,
				settings
			)
			_turn(turn)
	elif event.is_action_pressed("pause"):
		var captured := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if captured else Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	if _locked():
		var origin := pcam.follow_target.global_position
		var to_target := lock_on.target_point() - origin
		var target_yaw := MovementMath.yaw_of(to_target)
		yaw = MovementMath.turn_toward(yaw, target_yaw, lock_follow_speed, delta)
		var framing := framing_of(lock_on.target)
		var wanted := lock_pitch_degrees if framing == null else framing.lock_camera_pitch_degrees
		if framing != null and lock_on.target.has_method(&"lock_camera_pitch"):
			# One that climbs above her asks for its own view.
			wanted = lock_on.target.call(&"lock_camera_pitch", origin)
		pitch = lerpf(pitch, deg_to_rad(wanted), 1.0 - exp(-lock_follow_speed * delta))
	else:
		var stick := Input.get_vector("look_left", "look_right", "look_up", "look_down")
		var scale := lerpf(1.0, aim_sensitivity, aim_blend)
		if aiming and stick != Vector2.ZERO and aim_pull() != null:
			scale *= 1.0 - aim_pull_slowdown * GameSession.accessibility.aim_assist
		var settings := GameSession.camera
		var turn := look_delta(
			stick, stick_sensitivity * scale * delta, settings.stick_sensitivity, settings
		)
		_turn(turn)
	pitch = clampf(pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))
	_focus_left = maxf(_focus_left - delta, 0.0)
	_ease_view(delta)
	_update_fov(delta)
	_update_giant_view(delta)
	_update_aim_view(delta)
	_update_lock_view(delta)
	_place(delta)


## Down from where the view is, not from where the water keeps it from going.
func _turn(by: Vector2) -> void:
	yaw -= by.x
	if by.y > 0.0:
		pitch = minf(pitch, _water_view.x)
	pitch -= by.y


func _physics_process(delta: float) -> void:
	var feet := pcam.follow_target as CollisionObject3D
	if feet == null:
		return
	var found := CameraShelter.ceiling_over(
		feet.get_world_3d().direct_space_state, feet.global_position, wall_mask, [feet.get_rid()]
	)
	# The last ceiling is kept while the view pulls back out of a doorway.
	var sheltered := is_finite(found)
	if sheltered:
		_shelter_ceiling = found
	var step := delta / maxf(shelter_blend_time, 0.01)
	shelter_blend = move_toward(shelter_blend, 1.0 if sheltered else 0.0, step)
	if shelter_blend == 0.0:
		_shelter_ceiling = INF


## The creature data with its own camera framing, or null for the normal view.
static func framing_of(target: Node) -> CreatureData:
	if target == null or not "data" in target:
		return null
	var found := target.get("data") as CreatureData
	return found if found != null and found.lock_camera_length > 0.0 else null


## Eases the view back while a large creature is locked on.
func _update_giant_view(delta: float) -> void:
	var framing := framing_of(lock_on.target) if _locked() else null
	if framing != null:
		_giant = framing
	var step := delta / maxf(giant_blend_time, 0.01)
	giant_blend = move_toward(giant_blend, 1.0 if framing != null else 0.0, step)


## Moves the camera over the right shoulder while aiming (ease in and out).
func _update_aim_view(delta: float) -> void:
	var step := delta / maxf(aim_blend_time, 0.01)
	aim_blend = move_toward(aim_blend, 1.0 if aiming else 0.0, step)
	var t := ease(aim_blend, -2.0)
	var far := _base_spring
	var rise := 0.0
	if _giant != null:
		var g := ease(giant_blend, -2.0)
		far = lerpf(_base_spring, _giant.lock_camera_length, g)
		rise = _giant.lock_camera_rise * g
	far = lerpf(far, minf(far, shelter_spring), ease(shelter_blend, -2.0))
	_wanted = minf(lerpf(far, aim_spring_length, t), spring_limit)
	_offset = _base_offset + Vector3.UP * rise
	_roof = minf(ceiling, _shelter_ceiling - shelter_head_room)
	if is_finite(_roof):
		var room_above := _roof - pcam.follow_target.global_position.y
		_offset.y = clampf(room_above, MIN_PIVOT, _offset.y)


## Turns the view a little aside, so that the foe she is locked on is not behind her. Only the
## view: steps and blows still go toward the foe. The large ones have a framing of their own.
func _update_lock_view(delta: float) -> void:
	var goal := 0.0
	if _locked() and framing_of(lock_on.target) == null:
		var gap := lock_on.target_point() - pcam.follow_target.global_position
		var away := maxf(Vector2(gap.x, gap.z).length(), 0.01)
		goal = asin(minf(lock_side / away, sin(deg_to_rad(lock_side_most)))) * _close_to_side
		# Close by, the view over her shoulder already parts them, and a turn would lose the foe.
		goal *= 1.0 - _close_blend
	var moved := MovementMath.smooth_damp(_lock_turn.x, goal, _lock_turn.y, lock_side_time, delta)
	_lock_turn = moved
	var held := 1.0 if _locked() else 0.0
	_lock_hold = MovementMath.smooth_damp(_lock_hold.x, held, _lock_hold.y, lock_side_time, delta)
	if _locked() and _hold.is_finite():
		var eye := _hold + CameraArm.backward(Vector2(pitch, _view_yaw())) * _arm.length
		var way := lock_on.target_point() - eye
		var up := atan2(way.y, maxf(Vector2(way.x, way.z).length(), 0.5))
		up -= deg_to_rad(maxf((_base_fov + _wider()) * 0.5 - lock_top, 5.0))
		if _lock_hold.x < 0.05:
			_lock_floor = Vector2(up, 0.0)
		_lock_floor = MovementMath.smooth_damp(
			_lock_floor.x, up, _lock_floor.y, lock_side_time, delta
		)


## Beside her head instead of in it, when a wall leaves no room behind. `room` is what there is
## straight behind her: asked from her shoulder it would keep the view there by itself.
func _update_close_view(space: PhysicsDirectSpaceState3D, middle: Vector3, delta: float) -> void:
	# Without the tilt of the close view: over a low wall it would find room and undo itself.
	var look := Vector2(minf(pitch, _water_view.x), _view_yaw())
	var from := minf(close_from, _wanted)
	var room := _arm.free_length(space, middle, look, from, true)
	room = minf(room, _arm.free_length_after(CLOSE_AHEAD, space, middle, look, from))
	var near := 1.0 - smoothstep(minf(close_to, from * 0.5), from, room)
	near *= 1.0 - ease(aim_blend, -2.0)
	var moved := Vector2(near, 0.0)
	if delta > 0.0:
		moved = MovementMath.smooth_damp(
			_close_blend, near, _close_speed.x, close_time * 0.5, delta
		)
	_close_blend = moved.x
	_close_speed.x = moved.y
	if _close_blend < 0.01 and near == 0.0:
		return
	var beside := func(side: float) -> float:
		var hold := _arm.slide(space, middle, middle + _shoulder(side))
		return hold.distance_to(middle) + _arm.free_length(space, hold, look, from, true)
	var gain: float = beside.call(-_close_to_side) - beside.call(_close_to_side)
	if gain > (0.05 if _close_blend < 0.05 and not _locked() else SIDE_GAIN):
		_close_to_side = -_close_to_side
	if _close_blend < 0.05 or delta <= 0.0:
		_close_side = _close_to_side
		_close_speed.y = 0.0
		return
	moved = MovementMath.smooth_damp(
		_close_side, _close_to_side, _close_speed.y, close_time * 0.5, delta
	)
	_close_side = moved.x
	_close_speed.y = moved.y


## Where the view looks (pitch, yaw): as asked, and lower when it is squeezed over her head.
func _look() -> Vector2:
	var down := deg_to_rad(close_tilt) * _close_blend
	down *= clampf(0.6 - pitch * 2.0, 0.2, 1.0)
	var low := maxf(pitch - down, deg_to_rad(min_pitch_degrees))
	# Not so low that the foe she is locked on goes over the top of the view.
	low = lerpf(low, maxf(low, minf(pitch, _lock_floor.x)), _lock_hold.x)
	return Vector2(minf(low, _water_view.x), _view_yaw())


func _view_yaw() -> float:
	# Straight at the foe as soon as she aims: the shot goes where the crosshair is.
	return yaw + _lock_turn.x * (1.0 - ease(aim_blend, -2.0))


## Going from one side to the other the view passes over her head, not through it.
func _shoulder(side: float) -> Vector3:
	var beside := close_shoulder * Vector3(side, lerpf(1.0, close_lock_height, _lock_hold.x), 1.0)
	beside.y += OVER_HEAD * (1.0 - side * side)
	return shoulder_offset(beside, _view_yaw())


## Hangs the camera: the smoothed point over Wren, kept out of walls, and the free length behind.
func _place(delta: float) -> void:
	var feet := pcam.follow_target.get_global_transform_interpolated().origin
	var space := pcam.get_world_3d().direct_space_state
	var cut := _is_cut or Engine.get_physics_frames() < _cut_until
	_is_cut = false
	if not _last_feet.is_finite() or feet.distance_to(_last_feet) > MOVED:
		cut = true
	_last_feet = feet
	# The nearer the camera, the less it may lag: a step would carry her out of the view.
	# Not at once: when the arm shortens suddenly the lag would be made up in a single leap.
	var near := clampf(_arm.length / LOOSE_FROM, 0.15, 1.0)
	_loose = near if cut else lerpf(_loose, near, 1.0 - exp(-delta / LOOSE_TIME))
	_follow(feet + _offset, 0.0 if cut else delta, _loose)
	# The drawn walls are only in closed places: out in the open nobody pays for asking them.
	var closed := is_finite(ceiling) or drawn_walls
	_arm.mask = wall_mask if closed else wall_mask & ~CameraArm.DRAWN_LAYER
	var body := pcam.follow_target as CollisionObject3D
	if body != null:
		_arm.exclude = [body.get_rid()]
	var over := feet + Vector3.UP * CHEST
	var middle := _arm.slide(space, _arm.rise(space, over, feet + _offset), _hold)
	_update_close_view(space, middle, 0.0 if cut else delta)
	var aim := ease(aim_blend, -2.0)
	# Squeezed by a wall or aiming, the view has a side of its own.
	var side := Vector3.RIGHT * _base_side * (1.0 - _close_blend) * (1.0 - aim)
	var beside := shoulder_offset(aim_shoulder * aim + side, _view_yaw())
	beside += _shoulder(_close_side) * _close_blend
	var up := _arm.slide(space, middle, middle + Vector3.UP * beside.y)
	_watch_water(0.0 if cut else delta)
	var hold := _step_aside(space, up, beside * Vector3(1.0, 0.0, 1.0), 0.0 if cut else delta)
	var look := _look()
	var wanted := _wanted * _water_view.y
	if cut:
		_arm.reset(space, hold, look, wanted)
	else:
		_arm.step(space, hold, look, wanted, delta)
	pcam.set_third_person_rotation(Vector3(look.x, look.y, 0.0))
	pcam.follow_offset = hold - feet
	pcam.spring_length = _arm.length


## Over her shoulder, as far as there is room. The room is taken away fast and given back slowly:
## in a corner it comes and goes from one frame to the next.
func _step_aside(
	space: PhysicsDirectSpaceState3D, from: Vector3, by: Vector3, delta: float
) -> Vector3:
	var far := by.length()
	if far < 0.001:
		_no_room = 0.0
		_no_room_speed = 0.0
		return from
	var beside := _arm.slide(space, from, from + by, true)
	var less := far - from.distance_to(beside)
	if less > 0.01 and _is_shut(space, beside) and not _is_shut(space, from):
		# Along a rail or a wall at her shoulder the lens would be stopped on her back.
		less = far
	if delta > 0.0:
		var time := ROOM_TAKEN if less > _no_room else ROOM_GIVEN
		var moved := MovementMath.smooth_damp(_no_room, less, _no_room_speed, time, delta)
		less = moved.x
		_no_room_speed = moved.y
	else:
		_no_room_speed = 0.0
	_no_room = less
	return from + by * clampf(1.0 - less / far, 0.0, 1.0)


## True when behind `hold` there is no room for the lens to see her whole.
func _is_shut(space: PhysicsDirectSpaceState3D, hold: Vector3) -> bool:
	var least := minf(CameraArm.LEAST_BEFORE_THIN, _wanted)
	return _arm.free_length(space, hold, _look(), least, true) < least - 0.001


## Eases the point the camera hangs from toward `goal`; at once with no `delta`.
func _follow(goal: Vector3, delta: float, loose: float) -> void:
	if delta <= 0.0 or not _hold.is_finite():
		_hold = goal
		_hold_speed = Vector3.ZERO
		return
	for axis in 3:
		var time := follow_time_up if axis == Vector3.AXIS_Y else follow_time
		var moved := MovementMath.smooth_damp(
			_hold[axis], goal[axis], _hold_speed[axis], time * loose, delta
		)
		_hold[axis] = moved.x
		_hold_speed[axis] = moved.y


## How far up she may look before the lens goes under the water, and how near the camera comes
## for that. Both ease in and out: the shore is a line, the view must not feel it.
func _watch_water(delta: float) -> void:
	var up := deg_to_rad(max_pitch_degrees)
	var share := 1.0
	var surface := _surface_behind()
	if not is_nan(surface):
		var room := _hold.y - surface - water_gap
		up = minf(up, asin(clampf(room / minf(WATER_NEAR, _wanted), -0.4, 1.0)))
		var fall := -CameraArm.backward(_look()).y
		if fall > 0.01:
			share = clampf(room / fall / _wanted, minf(WATER_NEAR / _wanted, 1.0), 1.0)
	if delta <= 0.0:
		_water_view = Vector2(up, share)
		_water_speed = Vector2.ZERO
		return
	var moved := MovementMath.smooth_damp(_water_view.x, up, _water_speed.x, WATER_TIME, delta)
	_water_view.x = moved.x
	_water_speed.x = moved.y
	moved = MovementMath.smooth_damp(_water_view.y, share, _water_speed.y, WATER_TIME, delta)
	_water_view.y = moved.x
	_water_speed.y = moved.y


## Height of the water where the camera stands with all its length, NAN where it is dry.
func _surface_behind() -> float:
	if not water.is_valid() or not _hold.is_finite():
		return NAN
	var at := _hold + CameraArm.backward(Vector2(pitch, _view_yaw())) * _wanted
	return water.call(at)


## Puts the camera behind the player at once, without gliding there (doors, respawns).
func snap() -> void:
	if pcam == null:
		return
	pcam.set_third_person_rotation(Vector3(pitch, yaw, 0.0))
	# The roof of the place she leaves is not over the one she comes to.
	shelter_blend = 0.0
	_shelter_ceiling = INF
	_update_aim_view(0.0)
	_is_cut = true
	_cut_until = Engine.get_physics_frames() + SNAP_TICKS
	_lock_turn = Vector2.ZERO
	_close_blend = 0.0
	_close_speed = Vector2.ZERO


## The shoulder offset turned to face where the camera looks.
static func shoulder_offset(shoulder: Vector3, view_yaw: float) -> Vector3:
	return shoulder.rotated(Vector3.UP, view_yaw)


## Turn asked by `raw` input at `speed`, with the player's sensitivity and
## inversion (x = yaw, y = pitch).
static func look_delta(
	raw: Vector2, speed: float, multiplier: float, settings: CameraSettings
) -> Vector2:
	var flip := Vector2(-1.0 if settings.invert_x else 1.0, -1.0 if settings.invert_y else 1.0)
	return raw * flip * speed * multiplier


## The target the gamepad's light aim help leans toward, or null: only with the
## stick, and as strong as the comfort setting says (I-156).
func aim_pull() -> Node3D:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if camera == null or not _on_pad:
		return null
	return SlingAim.pull(camera, GameSession.accessibility.aim_assist, aim_range, aim_exclude)


## What the centre of the screen points at: {point, collider}. The point is
## `aim_range` metres ahead when nothing is hit. A target near the centre
## takes its place when the gamepad's aim help is on.
func aim_hit() -> Dictionary:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	if camera == null:
		return {}
	var from := camera.global_position
	var to := from - camera.global_basis.z * aim_range
	var query := PhysicsRayQueryParameters3D.create(from, to, aim_mask, aim_exclude)
	query.collide_with_areas = true
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(query)
	var pulled := aim_pull() if not hit.get("collider") is Hurtbox else null
	if pulled != null:
		var boxes := pulled.find_children("*", "Hurtbox", true, false)
		var box: Node = boxes[0] if not boxes.is_empty() else pulled
		return {"point": LockOn.point_of(pulled), "collider": box}
	if hit.is_empty():
		return {"point": to, "collider": null}
	return {"point": hit["position"], "collider": hit["collider"]}


## Narrows the view for [param seconds] (the page strike's tight shot).
## Off with the reduce-camera-motion option.
func focus(seconds: float) -> void:
	if not GameSession.accessibility.reduce_camera_motion:
		_focus_left = maxf(_focus_left, seconds)


## True while a focus shot narrows the view.
func is_focused() -> bool:
	return _focus_left > 0.0


## How much wider the view is with a wall right behind the camera (degrees). Off
## with the reduce-camera-motion option.
func _wider() -> float:
	if GameSession.accessibility.reduce_camera_motion:
		return 0.0
	return close_fov * _close_blend * (1.0 - ease(aim_blend, -2.0))


## Widens the view while sprinting: 0.3 s out, 0.5 s back. Off with the
## reduce-camera-motion option.
func _update_fov(delta: float) -> void:
	# A view that opens by itself with her speed needs no more.
	var is_open := _view != null and _view.fast_fov > _view.slow_fov
	var kick := sprint_fov_kick if sprinting and not is_open else 0.0
	if GameSession.accessibility.reduce_camera_motion:
		kick = 0.0
	if aiming:
		kick = -aim_fov
	if _focus_left > 0.0:
		kick = -focus_fov
	var rate := 1.0 / 0.3 if sprinting else 1.0 / 0.5
	if _focus_left > 0.0 or aiming:
		rate = 1.0 / 0.1
	kick += _wider()
	var target := _base_fov + kick
	var fov := move_toward(pcam.fov, target, maxf(absf(kick), sprint_fov_kick) * rate * delta)
	if absf(fov - pcam.fov) > 0.01:
		pcam.fov = fov


## Flat forward direction of the camera, for movement and lock-on picks.
func forward() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, yaw)


func _locked() -> bool:
	return lock_on != null and lock_on.is_locked()
