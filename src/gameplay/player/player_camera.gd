## Drives a THIRD_PERSON PhantomCamera3D from mouse and right stick, and
## swings it toward the lock-on target while one is held.
class_name PlayerCamera
extends Node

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

## Set by the player each frame: true while sprinting.
var sprinting := false
## Set by the player while aiming the sling.
var aiming := false

var yaw := 0.0
var pitch := deg_to_rad(-20.0)
var _base_fov := 75.0
var _focus_left := 0.0


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if pcam != null:
		_base_fov = pcam.fov


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var motion: InputEventMouseMotion = event
		if not _locked():
			yaw -= motion.relative.x * mouse_sensitivity
			pitch -= motion.relative.y * mouse_sensitivity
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
		pitch = lerpf(pitch, deg_to_rad(lock_pitch_degrees), 1.0 - exp(-lock_follow_speed * delta))
	else:
		var stick := Input.get_vector("look_left", "look_right", "look_up", "look_down")
		yaw -= stick.x * stick_sensitivity * delta
		pitch -= stick.y * stick_sensitivity * delta
	pitch = clampf(pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))
	pcam.set_third_person_rotation(Vector3(pitch, yaw, 0.0))
	_focus_left = maxf(_focus_left - delta, 0.0)
	_update_fov(delta)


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
