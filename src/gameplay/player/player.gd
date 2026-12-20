## Third-person player controller: run, sprint, jump, dodge, lock-on.
##
## Numbers come from `stats` (PlayerStats .tres). Intent comes from `input`,
## read from the device each physics frame unless `read_device_input` is
## off (tests and cutscenes fill `input` themselves).
class_name Player
extends CharacterBody3D

## Emitted on every state change, for animation and debug HUD.
signal state_changed(state: State)

enum State { MOVE, DODGE }

@export var stats: PlayerStats
@export var read_device_input := true

var state := State.MOVE
var input := PlayerInput.new()
## Yaw the movement is relative to. Updated from the camera rig.
var camera_yaw := 0.0

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _coyote_left := 0.0
var _jump_buffer_left := 0.0
var _state_time := 0.0
var _dodge_dir := Vector3.FORWARD
var _dodge_cooldown_left := 0.0

@onready var stamina: StaminaComponent = $StaminaComponent
@onready var lock_on: LockOn = $LockOn
@onready var visual: Node3D = $Visual
@onready var camera_rig: PlayerCamera = get_node_or_null("PlayerCamera")


func _ready() -> void:
	stamina.configure(stats)
	lock_on.lock_range = stats.lock_on_range
	lock_on.break_range = stats.lock_on_break_range


func _physics_process(delta: float) -> void:
	if read_device_input:
		input.read_device(delta)
	if camera_rig != null:
		camera_yaw = camera_rig.yaw
	_state_time += delta
	_dodge_cooldown_left = maxf(_dodge_cooldown_left - delta, 0.0)
	_handle_lock_on()
	match state:
		State.MOVE:
			_process_move(delta)
		State.DODGE:
			_process_dodge(delta)
	_apply_gravity(delta)
	move_and_slide()
	input.clear_presses()


## True during the dodge's invulnerability window.
func is_invulnerable() -> bool:
	return state == State.DODGE and _state_time < stats.dodge_iframes


## Flat direction the character faces (-Z of the visual).
func facing() -> Vector3:
	return -visual.global_basis.z


func _handle_lock_on() -> void:
	if input.lock_on_pressed:
		var view := camera_rig.forward() if camera_rig != null else facing()
		lock_on.toggle(view)
	if input.lock_cycle != 0:
		lock_on.cycle(input.lock_cycle)


func _process_move(delta: float) -> void:
	var on_floor := is_on_floor()
	_coyote_left = stats.coyote_time if on_floor else maxf(_coyote_left - delta, 0.0)
	_jump_buffer_left = maxf(_jump_buffer_left - delta, 0.0)
	if input.jump_pressed:
		_jump_buffer_left = stats.jump_buffer

	var dir := MovementMath.camera_relative(input.move, camera_yaw)
	var moving := dir.length_squared() > 0.01
	var sprinting := (
		input.sprint and moving and on_floor and stamina.drain(stats.sprint_cost_per_second, delta)
	)
	var speed := stats.sprint_speed if sprinting else stats.walk_speed
	var accel := stats.acceleration * (1.0 if on_floor else stats.air_control)
	velocity = MovementMath.approach(velocity, dir * speed, accel, delta)

	_update_facing(dir, sprinting, delta)

	if _jump_buffer_left > 0.0 and _coyote_left > 0.0 and stamina.spend(stats.jump_cost):
		velocity.y = stats.jump_velocity
		_jump_buffer_left = 0.0
		_coyote_left = 0.0
	elif input.dodge_pressed and on_floor and _dodge_cooldown_left <= 0.0:
		_try_dodge(dir)


func _update_facing(move_dir: Vector3, sprinting: bool, delta: float) -> void:
	var face_dir := move_dir
	if lock_on.is_locked() and not sprinting:
		face_dir = lock_on.target_point() - global_position
		face_dir.y = 0.0
	if face_dir.length_squared() < 0.01:
		return
	var yaw := MovementMath.turn_toward(
		visual.rotation.y, MovementMath.yaw_of(face_dir), stats.turn_speed, delta
	)
	visual.rotation.y = yaw


func _try_dodge(move_dir: Vector3) -> void:
	if not stamina.spend(stats.dodge_cost):
		return
	# No input: step back, as in most action games.
	_dodge_dir = move_dir.normalized() if move_dir.length_squared() > 0.01 else -facing()
	_set_state(State.DODGE)


func _process_dodge(_delta: float) -> void:
	var t := _state_time / stats.dodge_time
	# Ease out: fast start, slower end.
	var speed := stats.dodge_speed * (1.0 - t * t)
	velocity.x = _dodge_dir.x * speed
	velocity.z = _dodge_dir.z * speed
	if _state_time >= stats.dodge_time:
		_dodge_cooldown_left = stats.dodge_cooldown
		_set_state(State.MOVE)


func _apply_gravity(delta: float) -> void:
	if is_on_floor() and velocity.y <= 0.0:
		return
	var scale := stats.fall_gravity_scale if velocity.y < 0.0 else 1.0
	velocity.y -= _gravity * scale * delta


func _set_state(new_state: State) -> void:
	state = new_state
	_state_time = 0.0
	state_changed.emit(state)
