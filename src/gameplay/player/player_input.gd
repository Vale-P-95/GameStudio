## One frame of player intent. Filled from the device by `Player`, or by a
## test or replay that sets the fields directly.
##
## On the keyboard dodge (Alt) fires on press and sprint (Shift) is its own
## key. On the gamepad dodge and sprint share B (`dodge_sprint`, design
## section 3): a tap shorter than `TAP_TIME` dodges on release, holding
## longer sprints.
class_name PlayerInput
extends RefCounted

const TAP_TIME := 0.2
## Holding the switch button this long draws or puts away instead.
const STOW_HOLD := 0.35

var move := Vector2.ZERO
var sprint := false
## Slow walk, toggled by the walk key; sprinting overrides it.
var walking := false
## Goes low or gets up again.
var crouch_pressed := false
var jump_pressed := false
var dodge_pressed := false
var attack_light_pressed := false
var attack_heavy_pressed := false
var attack_heavy_held := false
var block_held := false
var block_pressed := false
var interact_held := false
var passage_pressed := false
## Active skill slot used this frame (0 or 1), or -1.
var skill_slot := -1
## Set by Player while a skill is equipped: the Passage button then casts on
## release, and held with an attack it uses a skill instead.
var skills_armed := false
var sling_pressed := false
var sling_held := false
## Loads the next kind of sling ammunition.
var sling_ammo_pressed := false
## Quick-tool slot pressed this frame (0-3), or -1.
var tool_pressed := -1
## The bow gesture (a tale action for the kappa).
var bow_pressed := false
var switch_weapon_pressed := false
## Draws the weapon or puts it away.
var weapon_toggle_pressed := false
var lock_on_pressed := false
var lock_cycle := 0
var _dodge_held_time := -1.0
var _chorded := false
var _switch_held_time := 0.0
var _read_frame := 0
## A dodge button already down when play resumed does nothing until released.
var _dodge_swallowed := false


## Reads the InputMap actions defined in project.godot.
func read_device(delta: float) -> void:
	move = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var dodge_held := Input.is_action_pressed("dodge_sprint")
	note_read(Engine.get_physics_frames(), dodge_held)
	update_dodge_button(dodge_held, delta)
	if Input.is_action_just_pressed("dodge"):
		dodge_pressed = true
	if Input.is_action_just_pressed("walk_toggle"):
		walking = not walking
	crouch_pressed = Input.is_action_just_pressed("crouch")
	sprint = sprint or Input.is_action_pressed("sprint")
	jump_pressed = Input.is_action_just_pressed("jump")
	attack_light_pressed = Input.is_action_just_pressed("attack_light")
	attack_heavy_pressed = Input.is_action_just_pressed("attack_heavy")
	attack_heavy_held = Input.is_action_pressed("attack_heavy")
	block_held = Input.is_action_pressed("block")
	block_pressed = Input.is_action_just_pressed("block")
	interact_held = Input.is_action_pressed("interact")
	_read_passage()
	sling_pressed = Input.is_action_just_pressed("sling")
	sling_held = Input.is_action_pressed("sling")
	sling_ammo_pressed = Input.is_action_just_pressed("sling_ammo")
	weapon_toggle_pressed = Input.is_action_just_pressed("weapon_toggle")
	var switch_held := Input.is_action_pressed("switch_weapon")
	# On the pad both sit on L3: aiming loads the next ammunition, else it switches.
	if switch_held and Input.is_action_pressed("sling_ammo"):
		if sling_held:
			switch_held = false
		else:
			sling_ammo_pressed = false
	update_switch_button(switch_held, delta)
	lock_on_pressed = Input.is_action_just_pressed("lock_on")
	bow_pressed = Input.is_action_just_pressed("bow")
	tool_pressed = -1
	for i in 4:
		if Input.is_action_just_pressed("tool_%d" % (i + 1)):
			tool_pressed = i
	lock_cycle = 0
	if Input.is_action_just_pressed("lock_target_next"):
		lock_cycle = 1
	elif Input.is_action_just_pressed("lock_target_prev"):
		lock_cycle = -1


## Tap: the Passage. Held with light or heavy: the skill in slot 0 or 1.
func _read_passage() -> void:
	skill_slot = -1
	if not skills_armed:
		passage_pressed = Input.is_action_just_pressed("passage")
		return
	if Input.is_action_just_pressed("passage"):
		_chorded = false
	if Input.is_action_pressed("passage"):
		if attack_light_pressed:
			skill_slot = 0
		elif attack_heavy_pressed:
			skill_slot = 1
		if skill_slot >= 0:
			_chorded = true
			attack_light_pressed = false
			attack_heavy_pressed = false
			attack_heavy_held = false
	passage_pressed = Input.is_action_just_released("passage") and not _chorded


## A tap of the switch button changes weapon on release; holding it draws or
## puts away.
func update_switch_button(held: bool, delta: float) -> void:
	switch_weapon_pressed = false
	if held:
		var before := _switch_held_time
		_switch_held_time += delta
		if before < STOW_HOLD and _switch_held_time >= STOW_HOLD:
			weapon_toggle_pressed = true
	else:
		switch_weapon_pressed = _switch_held_time > 0.0 and _switch_held_time < STOW_HOLD
		_switch_held_time = 0.0


## Physics frames skipped since the last read mean a menu held the game: the
## B that closed it must not dodge when let go.
func note_read(frame: int, dodge_held: bool) -> void:
	if frame - _read_frame > 1:
		_dodge_held_time = -1.0
		_dodge_swallowed = dodge_held
	_read_frame = frame


## Splits the shared dodge/sprint button into a tap (dodge) or hold (sprint).
func update_dodge_button(held: bool, delta: float) -> void:
	sprint = false
	if _dodge_swallowed:
		_dodge_swallowed = held
		return
	if held:
		_dodge_held_time = 0.0 if _dodge_held_time < 0.0 else _dodge_held_time + delta
		sprint = _dodge_held_time >= TAP_TIME
	elif _dodge_held_time >= 0.0:
		dodge_pressed = _dodge_held_time < TAP_TIME
		_dodge_held_time = -1.0


## Clears one-shot presses after they are consumed.
func clear_presses() -> void:
	crouch_pressed = false
	jump_pressed = false
	dodge_pressed = false
	block_pressed = false
	attack_light_pressed = false
	attack_heavy_pressed = false
	passage_pressed = false
	skill_slot = -1
	sling_pressed = false
	sling_ammo_pressed = false
	switch_weapon_pressed = false
	lock_on_pressed = false
	tool_pressed = -1
	bow_pressed = false
	lock_cycle = 0
