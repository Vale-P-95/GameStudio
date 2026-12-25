## Drives a THIRD_PERSON PhantomCamera3D from mouse and right stick, and
## swings it toward the lock-on target while one is held.
class_name PlayerCamera
extends Node

## Frames without damping after a snap: the addon ignores a teleport while damping is on, and
## the interpolated place of the player is still the old one in the first frame.
const SNAP_FRAMES := 4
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

var _shelter_ceiling := INF
var _giant: CreatureData
var _base_fov := 75.0
var _focus_left := 0.0
var _snap_left := 0
## The last thing the player touched was the gamepad.
var _on_pad := false
var _base_spring := 5.0
var _base_offset := Vector3(0, 1.5, 0)


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if pcam != null:
		_base_fov = pcam.fov
		_base_spring = pcam.spring_length
		_base_offset = pcam.follow_offset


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
			yaw -= turn.x
			pitch -= turn.y
	elif event.is_action_pressed("pause"):
		var captured := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if captured else Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _process(delta: float) -> void:
	if _snap_left > 0:
		_snap_left -= 1
		pcam.follow_damping = _snap_left == 0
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
		yaw -= turn.x
		pitch -= turn.y
	pitch = clampf(pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))
	pcam.set_third_person_rotation(Vector3(pitch, yaw, 0.0))
	_focus_left = maxf(_focus_left - delta, 0.0)
	_update_fov(delta)
	_update_giant_view(delta)
	_update_aim_view(delta)


func _physics_process(delta: float) -> void:
	var feet := pcam.follow_target as CollisionObject3D
	if feet == null:
		return
	var found := CameraShelter.ceiling_over(
		feet.get_world_3d().direct_space_state,
		feet.global_position,
		pcam.collision_mask,
		[feet.get_rid()]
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
	var spring := minf(lerpf(far, aim_spring_length, t), spring_limit)
	if absf(pcam.spring_length - spring) > 0.001:
		pcam.spring_length = spring
	var offset := _base_offset + Vector3.UP * rise + shoulder_offset(aim_shoulder, yaw) * t
	var roof := minf(ceiling, _shelter_ceiling - shelter_head_room)
	if is_finite(roof):
		var room_above := roof - pcam.follow_target.global_position.y
		offset.y = clampf(room_above, MIN_PIVOT, offset.y)
	if not pcam.follow_offset.is_equal_approx(offset):
		pcam.follow_offset = offset


## Puts the camera behind the player at once, without gliding there (doors, respawns).
func snap() -> void:
	if pcam == null:
		return
	pcam.set_third_person_rotation(Vector3(pitch, yaw, 0.0))
	_update_aim_view(0.0)
	pcam.follow_damping = false
	pcam.teleport_position()
	_snap_left = SNAP_FRAMES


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


## Widens the view while sprinting: 0.3 s out, 0.5 s back. Off with the
## reduce-camera-motion option.
func _update_fov(delta: float) -> void:
	var kick := sprint_fov_kick if sprinting else 0.0
	if GameSession.accessibility.reduce_camera_motion:
		kick = 0.0
	if aiming:
		kick = -aim_fov
	if _focus_left > 0.0:
		kick = -focus_fov
	var rate := 1.0 / 0.3 if sprinting else 1.0 / 0.5
	if _focus_left > 0.0 or aiming:
		rate = 1.0 / 0.1
	var target := _base_fov + kick
	var fov := move_toward(pcam.fov, target, maxf(absf(kick), sprint_fov_kick) * rate * delta)
	if absf(fov - pcam.fov) > 0.01:
		pcam.fov = fov


## Flat forward direction of the camera, for movement and lock-on picks.
func forward() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, yaw)


func _locked() -> bool:
	return lock_on != null and lock_on.is_locked()
