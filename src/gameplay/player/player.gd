## Wren: third-person controller and melee/sling combat.
##
## Numbers come from `stats` (PlayerStats .tres) and the carried weapons.
## Intent comes from `input`, read from the device each physics frame unless
## `read_device_input` is off (tests and cutscenes fill `input` themselves).
## Combat rules: design/mechanics/meccaniche-di-gioco.md, section 3.
class_name Player
extends CharacterBody3D

## Emitted on every state change, for animation and debug HUD.
signal state_changed(state: State)
## Emitted when the active melee weapon changes.
signal weapon_changed(weapon: Weapon)
## Formula progress 0-1 while it is spoken; -1 when it stops or completes.
signal formula_progress(ratio: float)
## Touched the ground after being airborne, falling at `fall_speed` m/s.
signal landed(fall_speed: float)
## A melee attack began (every combo step), for animation and effects.
signal attack_started(attack: AttackData)
## Charge level of a held heavy attack changed (0 when the charge ends).
signal charge_level_changed(level: int)

## States after SKID are the traversal moves (piano del moveset, mosse 5-10):
## VAULT and LEDGE drive the body along a path, CLIMB moves on a marked wall,
## SLIDE runs low, ROLL and LAND_HARD follow a high fall.
enum State {
	MOVE,
	DODGE,
	ATTACK,
	BLOCK,
	HURT,
	DEAD,
	FORMULA,
	SKID,
	VAULT,
	LEDGE,
	SLIDE,
	CLIMB,
	ROLL,
	LAND_HARD,
}
enum Queued { NONE, LIGHT, HEAVY }

@export var stats: PlayerStats
@export var read_device_input := true

var state := State.MOVE
var input := PlayerInput.new()
## Yaw the movement is relative to. Updated from the camera rig.
var camera_yaw := 0.0
var weapon_index := 0
## Seconds of grip left on a long climb (I-47).
var grip := 0.0

var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _coyote_left := 0.0
var _jump_buffer_left := 0.0
var _state_time := 0.0
var _dodge_dir := Vector3.FORWARD
var _dodge_cooldown_left := 0.0
var _weapon_stats: WeaponStats
var _light_attacks: Array[AttackData] = []
var _heavy_attack: AttackData
var _heavy_followup: AttackData
var _running_attack: AttackData
var _air_attack: AttackData
var _dodge_attack: AttackData
var _charge_open := false
var _charge_held := 0.0
var _charge_level := 0
var _dodge_attack_left := 0.0
var _sweep_queued := false
var _sling_attack: AttackData
var _attack: AttackData
var _combo_index := 0
var _queued := Queued.NONE
var _hit_active := false
var _knockback := Vector3.ZERO
var _spawn := Transform3D.IDENTITY
var _pose_tween: Tween
var _formula_target: Node3D
var _was_on_floor := true
var _sprinting := false
var _skid_dir := Vector3.ZERO
var _last_yaw := 0.0
var _air_peak_y := 0.0
var _dodge_buffer_left := 0.0
var _path_from := Vector3.ZERO
var _path_to := Vector3.ZERO
var _path_arc := 0.0
var _path_time := 0.0
var _path_exit_velocity := Vector3.ZERO
var _slide_dir := Vector3.FORWARD
var _slide_start_speed := 0.0
var _climb_normal := Vector3.BACK
var _climb_time := 0.0
var _stand_height := 1.8

@onready var stamina: StaminaComponent = $StaminaComponent
@onready var health: HealthComponent = $HealthComponent
@onready var flow: FlowComponent = $FlowComponent
@onready var lock_on: LockOn = $LockOn
@onready var visual: Node3D = $Visual
@onready var hitbox: Hitbox = $Visual/Hitbox
@onready var hitbox_shape: CollisionShape3D = $Visual/Hitbox/CollisionShape3D
@onready var camera_rig: PlayerCamera = get_node_or_null("PlayerCamera")
@onready var weapon_pivot: Node3D = $Visual/WeaponPivot
@onready var passage_caster: PassageCaster = get_node_or_null("PassageCaster")
## Animated body (mannequin); null keeps the placeholder capsule poses.
@onready var body: Node3D = get_node_or_null("Visual/Body3D")
@onready var body_shape: CollisionShape3D = $CollisionShape3D
@onready var trail: WeaponTrail = get_node_or_null("WeaponTrail")


func _ready() -> void:
	_spawn = global_transform
	stamina.configure(stats)
	health.max_health = stats.max_health
	health.hurt_iframes = stats.hurt_iframes
	health.reset()
	flow.max_flow = stats.max_flow
	lock_on.lock_range = stats.lock_on_range
	lock_on.break_range = stats.lock_on_break_range
	health.damaged.connect(_on_damaged)
	health.died.connect(_on_died)
	hitbox.hit_confirmed.connect(_on_hit_confirmed)
	charge_level_changed.connect(_tint_weapon)
	_last_yaw = visual.rotation.y
	# Own copy: the slide changes the capsule height.
	body_shape.shape = body_shape.shape.duplicate()
	_stand_height = (body_shape.shape as CapsuleShape3D).height
	grip = stats.climb_grip
	_air_peak_y = global_position.y
	_mount_weapon()
	equip(0)


func _physics_process(delta: float) -> void:
	if read_device_input:
		input.read_device(delta)
	if camera_rig != null:
		camera_yaw = camera_rig.yaw
	_state_time += delta
	_dodge_cooldown_left = maxf(_dodge_cooldown_left - delta, 0.0)
	_dodge_buffer_left = maxf(_dodge_buffer_left - delta, 0.0)
	_dodge_attack_left = maxf(_dodge_attack_left - delta, 0.0)
	if state != State.DEAD:
		_handle_lock_on()
	match state:
		State.MOVE:
			_process_move(delta)
		State.DODGE:
			_process_dodge(delta)
		State.ATTACK:
			_process_attack(delta)
		State.BLOCK:
			_process_block(delta)
		State.HURT:
			_process_hurt(delta)
		State.DEAD:
			_process_dead(delta)
		State.FORMULA:
			_process_formula(delta)
		State.SKID:
			_process_skid(delta)
		State.VAULT, State.LEDGE:
			_process_path(delta)
		State.SLIDE:
			_process_slide(delta)
		State.CLIMB:
			_process_climb(delta)
		State.ROLL:
			_process_roll(delta)
		State.LAND_HARD:
			_process_hard_landing(delta)
	if state != State.VAULT and state != State.LEDGE:
		_apply_gravity(delta)
		var fall_speed := -velocity.y
		move_and_slide()
		_check_landing(fall_speed)
	_update_lean(delta)
	input.clear_presses()


## Equips melee weapon `index` and rebuilds its attacks from the moveset.
func equip(index: int) -> void:
	if stats.melee_weapons.is_empty():
		return
	weapon_index = wrapi(index, 0, stats.melee_weapons.size())
	var weapon := current_weapon()
	_weapon_stats = weapon.compute_stats()
	_light_attacks.clear()
	for move in weapon.family.light_moves:
		_light_attacks.append(weapon.build_attack(move, _weapon_stats))
	_heavy_attack = weapon.build_attack(weapon.family.heavy_move, _weapon_stats)
	var family := weapon.family
	_heavy_followup = _build_optional(weapon, family.heavy_followup_move, _heavy_attack)
	_running_attack = _build_optional(weapon, family.running_move, _light_attacks[0])
	_air_attack = _build_optional(weapon, family.air_move, null)
	_dodge_attack = _build_optional(weapon, family.dodge_move, _light_attacks[0])
	if stats.ranged_weapon != null:
		var ranged := stats.ranged_weapon
		_sling_attack = ranged.build_attack(ranged.family.light_moves[0])
	weapon_changed.emit(weapon)


func current_weapon() -> Weapon:
	return stats.melee_weapons[weapon_index]


## True while any creature has Wren as its target (it has spotted her).
func is_in_combat() -> bool:
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		if node.has_method(&"target") and node.call(&"target") == self:
			return true
	return false


## True during the dodge's invulnerability window.
func is_invulnerable() -> bool:
	return state == State.DODGE and _state_time < stats.dodge_iframes


## Creatures drop Wren as a target while Wren has faded.
func is_targetable_by_creatures() -> bool:
	return state != State.DEAD


## Flat direction the character faces (-Z of the visual).
func facing() -> Vector3:
	return -visual.global_basis.z


## Seconds the guard has been raised, or -1 if it is down.
func guard_time() -> float:
	return _state_time if state == State.BLOCK else -1.0


## Hurtbox hook: dodge, parry and block decide what a hit does.
func filter_hit(info: DamageInfo) -> bool:
	if state == State.DEAD:
		return false
	if is_invulnerable():
		if _state_time <= stats.close_dodge_window:
			flow.add(stats.flow_on_close_dodge)
		return false
	match Guard.resolve(guard_time(), stats.parry_window, facing(), info.direction, info.parryable):
		Guard.Result.PARRY:
			info.parried = true
			flow.add(stats.flow_on_parry)
			if info.attacker != null and info.attacker.has_method("on_parried"):
				info.attacker.on_parried(self, _weapon_stats.posture * 3.0)
			Feedback.emit(Feedback.Tier.MEDIUM, weapon_pivot.global_position, Feedback.INK, 0.08)
			return false
		Guard.Result.BLOCK:
			var cost := info.amount * stats.block_stamina_per_damage
			if stamina.current >= cost:
				stamina.spend(cost)
				info.blocked = true
				info.amount = Guard.blocked_damage(info.amount, _weapon_stats.guard)
			else:
				# Guard break: the full hit goes through.
				stamina.spend(stamina.current)
	info.amount *= CombatTypes.defense_scale(stats.defense)
	return true


## The nearest creature within reach that can be written back onto its
## page, or null. Drives the HUD prompt and the formula.
func formula_candidate() -> Node3D:
	var best: Node3D = null
	var best_dist := stats.formula_range
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		if not (node is Node3D and node.has_method("can_be_catalogued")):
			continue
		var d: float = (node as Node3D).global_position.distance_to(global_position)
		if d <= best_dist and node.can_be_catalogued():
			best = node
			best_dist = d
	return best


## Puts Wren back at the spawn point with full Ink and stamina.
func respawn() -> void:
	global_transform = _spawn
	velocity = Vector3.ZERO
	health.reset()
	stamina.configure(stats)
	_set_state(State.MOVE)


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
	var sprinting := input.sprint and moving and on_floor and _pay_sprint(delta)
	if sprinting and not _sprinting:
		Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.DUST, 0.0)
	_sprinting = sprinting
	if camera_rig != null:
		camera_rig.sprinting = sprinting
	if _try_traversal(dir, on_floor):
		return
	if on_floor and moving and _should_skid(dir):
		_skid_dir = dir.normalized()
		_set_state(State.SKID)
		return
	var speed := stats.sprint_speed if sprinting else stats.walk_speed
	var accel := stats.acceleration * (1.0 if on_floor else stats.air_control)
	velocity = MovementMath.approach(velocity, dir * speed, accel, delta)
	_update_facing(dir, sprinting, delta)

	if input.switch_weapon_pressed:
		equip(weapon_index + 1)
	if _jump_buffer_left > 0.0 and _coyote_left > 0.0 and stamina.spend(stats.jump_cost):
		velocity.y = stats.jump_velocity
		_jump_buffer_left = 0.0
		_coyote_left = 0.0
	elif not on_floor:
		if input.dodge_pressed:
			_dodge_buffer_left = stats.landing_roll_buffer
		elif (input.attack_light_pressed or input.attack_heavy_pressed) and _air_attack != null:
			_start_attack(_air_attack, -1)
		return
	elif input.dodge_pressed and sprinting and not lock_on.is_locked():
		_start_slide()
	elif input.dodge_pressed and _dodge_cooldown_left <= 0.0:
		_try_dodge(dir)
	elif input.attack_light_pressed and _dodge_attack_left > 0.0:
		_start_attack(_dodge_attack, -1)
	elif input.attack_light_pressed and sprinting:
		_start_attack(_running_attack, -1)
	elif input.attack_light_pressed:
		_start_attack(_light_attacks[0], 0)
	elif input.attack_heavy_pressed:
		_start_attack(_heavy_attack, -1)
	elif input.sling_pressed:
		_throw_sling()
	elif input.passage_pressed and passage_caster != null:
		passage_caster.try_cast()
	elif input.interact_held and formula_candidate() != null:
		_formula_target = formula_candidate()
		_set_state(State.FORMULA)
	elif input.block_held:
		_set_state(State.BLOCK)


func _update_facing(move_dir: Vector3, sprinting: bool, delta: float, speed_scale := 1.0) -> void:
	var face_dir := move_dir
	if lock_on.is_locked() and not sprinting:
		face_dir = lock_on.target_point() - global_position
		face_dir.y = 0.0
	if face_dir.length_squared() < 0.01:
		return
	visual.rotation.y = MovementMath.turn_toward(
		visual.rotation.y, MovementMath.yaw_of(face_dir), stats.turn_speed * speed_scale, delta
	)


func _try_dodge(move_dir: Vector3) -> void:
	if not stamina.spend(stats.dodge_cost):
		return
	# No input: step back, as in most action games.
	_dodge_dir = move_dir.normalized() if move_dir.length_squared() > 0.01 else -facing()
	_set_state(State.DODGE)


func _process_dodge(_delta: float) -> void:
	if input.attack_light_pressed:
		_sweep_queued = true
	var t := _state_time / stats.dodge_time
	# Ease out: fast start, slower end.
	var speed := stats.dodge_speed * (1.0 - t * t)
	velocity.x = _dodge_dir.x * speed
	velocity.z = _dodge_dir.z * speed
	if _state_time >= stats.dodge_time:
		_dodge_cooldown_left = stats.dodge_cooldown
		_dodge_attack_left = stats.dodge_attack_window
		_set_state(State.MOVE)
		if _sweep_queued and is_on_floor():
			_start_attack(_dodge_attack, -1)


func _start_attack(attack: AttackData, combo_index: int) -> void:
	if not stamina.spend(attack.stamina_cost):
		return
	_attack = attack
	_combo_index = combo_index
	_queued = Queued.NONE
	_hit_active = false
	_sweep_queued = false
	_dodge_attack_left = 0.0
	if _charge_level > 0:
		charge_level_changed.emit(0)
	_charge_open = attack.charge_time > 0.0
	_charge_held = 0.0
	_charge_level = 0
	_fit_hitbox(attack)
	# Snap toward the lock target, or the stick, before committing.
	var dir := MovementMath.camera_relative(input.move, camera_yaw)
	if lock_on.is_locked():
		dir = lock_on.target_point() - global_position
	dir.y = 0.0
	if dir.length_squared() > 0.01:
		visual.rotation.y = MovementMath.yaw_of(dir)
	_set_state(State.ATTACK)
	attack_started.emit(attack)
	if body == null:
		_play_attack_pose(attack)


func _process_attack(delta: float) -> void:
	if input.attack_light_pressed:
		_queued = Queued.LIGHT
	elif input.attack_heavy_pressed:
		_queued = Queued.HEAVY
	if _charge_open and _state_time >= _attack.windup and _hold_charge(delta):
		return
	var a := _attack
	var active_end := a.windup + a.active
	if a.until_ground and _state_time >= a.windup:
		if not is_on_floor():
			# Falling strike: the hit stays live until Wren lands.
			_state_time = minf(_state_time, active_end - 0.001)
			velocity.y = -a.dive_speed
		elif _state_time < active_end:
			_state_time = active_end
			Feedback.emit(Feedback.Tier.MEDIUM, global_position, Feedback.INK, 0.0)
	if not a.until_ground:
		var lunge := stats.attack_lunge if _state_time < a.windup else 0.0
		if a.travel_speed > 0.0 and _state_time >= a.windup and _state_time < active_end:
			lunge = a.travel_speed
		var target := facing() * lunge
		velocity = MovementMath.approach(velocity, target, stats.acceleration, delta)

	if not _hit_active and _state_time >= a.windup and _state_time < active_end:
		_hit_active = true
		hitbox.activate(a)
		if trail != null:
			trail.start(a.trail_color, a.trail_life)
	elif _hit_active and _state_time >= active_end:
		_hit_active = false
		hitbox.deactivate()
		if trail != null:
			trail.stop()

	# Lights can be cut by a dodge once the hit is over; heavies commit (I-49).
	if a.cancel_into_dodge and _state_time >= active_end and input.dodge_pressed:
		_try_dodge(MovementMath.camera_relative(input.move, camera_yaw))
		if state == State.DODGE:
			return
	# Chain from the start of recovery, inside the combo window.
	if _state_time >= active_end and _state_time <= active_end + stats.combo_window:
		var next := _combo_index + 1
		if _queued == Queued.LIGHT and _combo_index >= 0 and next < _light_attacks.size():
			_start_attack(_light_attacks[next], next)
			return
		if _queued == Queued.HEAVY:
			_start_attack(_heavy_followup if _combo_index >= 0 else _heavy_attack, -1)
			return
	if _state_time >= a.total_time():
		_set_state(State.MOVE)


## Holds a charged heavy at the end of its windup (mossa 14). Returns true
## while the charge goes on; on release the attack carries the level reached.
func _hold_charge(delta: float) -> bool:
	var a := _attack
	if input.attack_heavy_held and _charge_held < a.charge_time:
		_charge_held += delta
		_state_time = a.windup
		velocity = MovementMath.approach(velocity, Vector3.ZERO, stats.acceleration, delta)
		var level := a.charge_level(_charge_held)
		if level != _charge_level:
			_charge_level = level
			charge_level_changed.emit(level)
			Feedback.emit(Feedback.Tier.SMALL, weapon_pivot.global_position, Feedback.INK, 0.0)
		if input.dodge_pressed:
			_try_dodge(MovementMath.camera_relative(input.move, camera_yaw))
		return state == State.ATTACK
	_charge_open = false
	if _charge_level > 0:
		_attack = a.charged(_charge_level)
	return false


## Charge level of the heavy being held, 0 when none.
func charge_level() -> int:
	return _charge_level


func _build_optional(weapon: Weapon, move: AttackData, fallback: AttackData) -> AttackData:
	return weapon.build_attack(move, _weapon_stats) if move != null else fallback


func _process_block(delta: float) -> void:
	var dir := MovementMath.camera_relative(input.move, camera_yaw)
	velocity = MovementMath.approach(
		velocity, dir * stats.walk_speed * 0.4, stats.acceleration, delta
	)
	_update_facing(dir, false, delta, 0.5)
	if not input.block_held:
		_set_state(State.MOVE)
	elif input.dodge_pressed and _dodge_cooldown_left <= 0.0:
		_try_dodge(dir)


func _process_hurt(delta: float) -> void:
	velocity.x = _knockback.x
	velocity.z = _knockback.z
	_knockback = _knockback.move_toward(Vector3.ZERO, 20.0 * delta)
	if _state_time >= stats.hurt_time:
		_set_state(State.MOVE)


## Holding the button speaks the formula (design section 4): 2 s, standing
## still. Letting go or taking a hit (HURT) interrupts it.
func _process_formula(delta: float) -> void:
	velocity = MovementMath.approach(velocity, Vector3.ZERO, stats.acceleration, delta)
	if not is_instance_valid(_formula_target) or not _formula_target.can_be_catalogued():
		_set_state(State.MOVE)
		return
	_update_facing(_formula_target.global_position - global_position, false, delta)
	if not input.interact_held:
		_set_state(State.MOVE)
		return
	var ratio := clampf(_state_time / stats.formula_time, 0.0, 1.0)
	formula_progress.emit(ratio)
	if ratio >= 1.0:
		_formula_target.write_into_page()
		_set_state(State.MOVE)


## Sprinting and reversing the stick: plant a foot and turn (piano, mossa 3).
func _should_skid(dir: Vector3) -> bool:
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	if flat.length() < stats.skid_min_speed or lock_on.is_locked():
		return false
	return rad_to_deg(flat.angle_to(dir)) >= stats.skid_angle_degrees


func _process_skid(delta: float) -> void:
	velocity.x = move_toward(velocity.x, 0.0, stats.acceleration * 1.5 * delta)
	velocity.z = move_toward(velocity.z, 0.0, stats.acceleration * 1.5 * delta)
	if _state_time >= stats.skid_time:
		visual.rotation.y = MovementMath.yaw_of(_skid_dir)
		velocity.x = _skid_dir.x * stats.walk_speed
		velocity.z = _skid_dir.z * stats.walk_speed
		_set_state(State.MOVE)


func _check_landing(fall_speed: float) -> void:
	var on_floor := is_on_floor()
	if state == State.CLIMB:
		_air_peak_y = global_position.y
	elif not on_floor:
		_air_peak_y = global_position.y if _was_on_floor else maxf(_air_peak_y, global_position.y)
	if on_floor and not _was_on_floor:
		landed.emit(fall_speed)
		_on_touchdown(_air_peak_y - global_position.y)
		if fall_speed >= stats.heavy_landing_speed:
			Feedback.emit(Feedback.Tier.MEDIUM, global_position, Feedback.DUST, 0.0)
			_squash(Vector3(1.15, 0.82, 1.15))
		else:
			Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.DUST, 0.0)
	_was_on_floor = on_floor


## Leans the body into turns, scaled by speed (visual only, never collision).
func _update_lean(delta: float) -> void:
	var target := body if body != null else visual
	var yaw_rate := wrapf(visual.rotation.y - _last_yaw, -PI, PI) / maxf(delta, 0.0001)
	_last_yaw = visual.rotation.y
	var speed_ratio := Vector3(velocity.x, 0.0, velocity.z).length() / stats.sprint_speed
	var lean := clampf(-yaw_rate * 0.06 * speed_ratio, -1.0, 1.0)
	var wanted := deg_to_rad(stats.lean_max_degrees) * lean
	target.rotation.z = lerpf(target.rotation.z, wanted, 1.0 - exp(-10.0 * delta))


## With an animated body, the pole rides in the right hand.
func _mount_weapon() -> void:
	var socket := get_node_or_null("Visual/Body3D/Rig/Skeleton3D/HandR/PoleSocket")
	if body == null or socket == null:
		return
	weapon_pivot.reparent(socket, false)
	weapon_pivot.transform = Transform3D.IDENTITY


## Squash then spring back with overshoot (skill `game-feel`, pattern 3).
func _squash(amount: Vector3) -> void:
	var target := body if body != null else visual
	target.scale = amount
	var tween := create_tween()
	var spring := tween.tween_property(target, "scale", Vector3.ONE, 0.22)
	spring.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _process_dead(delta: float) -> void:
	velocity = MovementMath.approach(velocity, Vector3.ZERO, stats.acceleration, delta)
	if _state_time >= stats.respawn_delay:
		respawn()


func _throw_sling() -> void:
	if _sling_attack == null or not stamina.spend(_sling_attack.stamina_cost):
		return
	var origin := global_position + Vector3.UP * 1.4 + facing() * 0.5
	var aim := camera_rig.forward() if camera_rig != null else facing()
	if lock_on.is_locked():
		aim = lock_on.target_point() - origin
		visual.rotation.y = MovementMath.yaw_of(Vector3(aim.x, 0.0, aim.z))
	var stone := SlingStone.create(self, _sling_attack, aim, stats.sling_projectile_speed)
	get_parent().add_child(stone)
	stone.global_position = origin


## Placeholder animation: pull the pole back in windup, thrust in active.
func _play_attack_pose(attack: AttackData) -> void:
	if _pose_tween != null:
		_pose_tween.kill()
	weapon_pivot.position.z = 0.0
	_pose_tween = create_tween()
	_pose_tween.tween_property(weapon_pivot, "position:z", 0.45, attack.windup)
	_pose_tween.tween_property(weapon_pivot, "position:z", -0.6, attack.active)
	_pose_tween.tween_property(weapon_pivot, "position:z", 0.0, attack.recovery)


func _set_guard_pose(raised: bool) -> void:
	if _pose_tween != null:
		_pose_tween.kill()
	_pose_tween = create_tween()
	var angle := deg_to_rad(-60.0) if raised else 0.0
	_pose_tween.tween_property(weapon_pivot, "rotation:z", angle, 0.08)


func _fit_hitbox(attack: AttackData) -> void:
	var box := hitbox_shape.shape as BoxShape3D
	if box == null:
		return
	if attack.hit_centered:
		box.size = Vector3(attack.hit_width, 1.2, attack.hit_width)
		hitbox_shape.position = Vector3(0.0, 1.0, 0.0)
	else:
		box.size = Vector3(attack.hit_width, 1.2, attack.reach)
		hitbox_shape.position = Vector3(0.0, 1.0, -attack.reach * 0.5)


func _apply_gravity(delta: float) -> void:
	if state == State.CLIMB or (is_on_floor() and velocity.y <= 0.0):
		return
	var scale := stats.fall_gravity_scale if velocity.y < 0.0 else 1.0
	velocity.y -= _gravity * scale * delta


func _set_state(new_state: State) -> void:
	if state == State.ATTACK and new_state != State.ATTACK:
		hitbox.deactivate()
		_hit_active = false
		if trail != null:
			trail.stop()
		if _charge_level > 0 or _charge_open:
			_charge_open = false
			_charge_level = 0
			charge_level_changed.emit(0)
	if body == null and (state == State.BLOCK) != (new_state == State.BLOCK):
		_set_guard_pose(new_state == State.BLOCK)
	if new_state != State.MOVE and _sprinting:
		_sprinting = false
		if camera_rig != null:
			camera_rig.sprinting = false
	if state == State.FORMULA and new_state != State.FORMULA:
		_formula_target = null
		formula_progress.emit(-1.0)
	if state == State.SLIDE and new_state != State.SLIDE:
		_set_body_height(_stand_height)
	if state in [State.CLIMB, State.VAULT, State.LEDGE]:
		# A fall is measured from where the traversal move ended.
		_air_peak_y = global_position.y
		_was_on_floor = false
	state = new_state
	_state_time = 0.0
	state_changed.emit(state)


func _on_damaged(info: DamageInfo) -> void:
	if health.is_dead() or info.blocked:
		return
	_knockback = info.direction * info.knockback
	_set_state(State.HURT)


func _on_died() -> void:
	_set_state(State.DEAD)
	Events.actor_died.emit(self)


func _on_hit_confirmed(_info: DamageInfo) -> void:
	flow.add(stats.flow_on_hit)


func _pay_sprint(delta: float) -> bool:
	if stats.sprint_free_out_of_combat and not is_in_combat():
		return true
	return stamina.drain(stats.sprint_cost_per_second, delta)


# --- Traversal (piano del moveset, mosse 5-10) -------------------------------


## Vault, ledge grab or climb, if the terrain ahead allows one. Returns true
## when a traversal move started.
func _try_traversal(dir: Vector3, on_floor: bool) -> bool:
	var moving := dir.length_squared() > 0.01
	var wants_ledge := _jump_buffer_left > 0.0
	if not moving and not wants_ledge:
		return false
	var ahead := dir.normalized() if moving else facing()
	var obstacle := _scan(ahead)
	if not obstacle.found:
		return false
	var into := -obstacle.normal
	var facing_wall := ahead.dot(into) > 0.6
	var feet := global_position
	if wants_ledge and obstacle.has_top and facing_wall:
		if obstacle.height > stats.vault_max_height and obstacle.height <= stats.ledge_max_height:
			_jump_buffer_left = 0.0
			_start_ledge(obstacle)
			return true
	if obstacle.climbable and facing_wall and moving:
		var near := Vector2(obstacle.face_point.x - feet.x, obstacle.face_point.z - feet.z).length()
		if near < 0.5 and (not obstacle.has_top or obstacle.height > stats.vault_max_height):
			_start_climb(obstacle)
			return true
	var flat_speed := Vector3(velocity.x, 0.0, velocity.z).length()
	if (
		on_floor
		and facing_wall
		and obstacle.has_top
		and obstacle.thin
		and flat_speed >= stats.vault_min_speed
		and obstacle.height >= stats.vault_min_height
		and obstacle.height <= stats.vault_max_height
	):
		_start_vault(obstacle, flat_speed)
		return true
	return false


func _scan(ahead: Vector3) -> TraversalProbe.Obstacle:
	return TraversalProbe.scan(
		get_world_3d().direct_space_state,
		global_position,
		ahead,
		stats.traversal_reach,
		stats.vault_max_depth,
		collision_mask,
		[get_rid()]
	)


## Mossa 6: hand on the obstacle, legs over, speed kept.
func _start_vault(obstacle: TraversalProbe.Obstacle, speed: float) -> void:
	var into := -obstacle.normal
	var face := Vector3(obstacle.face_point.x, global_position.y, obstacle.face_point.z)
	var landing := face + into * (stats.vault_max_depth + 0.45)
	landing.y = _ground_height(landing, obstacle.top_point.y + 0.5, global_position.y)
	visual.rotation.y = MovementMath.yaw_of(into)
	var arc := obstacle.top_point.y + 0.25 - maxf(global_position.y, landing.y)
	_start_path(landing, arc, stats.vault_time, into * speed)
	_set_state(State.VAULT)


## Mossa 7: grabs the edge and pulls up onto it.
func _start_ledge(obstacle: TraversalProbe.Obstacle) -> void:
	var into := -obstacle.normal
	var top := obstacle.top_point + into * 0.35
	visual.rotation.y = MovementMath.yaw_of(into)
	_start_path(top, 0.0, stats.ledge_time, Vector3.ZERO)
	Feedback.emit(Feedback.Tier.SMALL, obstacle.top_point, Feedback.DUST, 0.0)
	_set_state(State.LEDGE)


func _start_path(to: Vector3, arc: float, seconds: float, exit_velocity: Vector3) -> void:
	_path_from = global_position
	_path_to = to
	_path_arc = maxf(arc, 0.0)
	_path_time = seconds
	_path_exit_velocity = exit_velocity
	velocity = Vector3.ZERO


## Moves the body along the vault arc or the ledge climb. Collision is off the
## hook here: the sensors already checked the path.
func _process_path(_delta: float) -> void:
	var t := clampf(_state_time / _path_time, 0.0, 1.0)
	global_position = path_point(_path_from, _path_to, _path_arc, t, state == State.LEDGE)
	if t >= 1.0:
		velocity = _path_exit_velocity
		_set_state(State.MOVE)


## Point at [param t] (0-1) of a traversal path. A vault is an arc of height
## [param arc] over the straight line; a ledge climb rises first, then steps in.
static func path_point(
	from: Vector3, to: Vector3, arc: float, t: float, rise_first: bool
) -> Vector3:
	if rise_first:
		var up := clampf(t / 0.6, 0.0, 1.0)
		var across := clampf((t - 0.6) / 0.4, 0.0, 1.0)
		var p := from.lerp(Vector3(to.x, from.y, to.z), across)
		p.y = lerpf(from.y, to.y, up)
		return p
	var point := from.lerp(to, t)
	point.y += arc * 4.0 * t * (1.0 - t)
	return point


func _ground_height(point: Vector3, from_y: float, fallback: float) -> float:
	var query := PhysicsRayQueryParameters3D.create(
		Vector3(point.x, from_y, point.z),
		Vector3(point.x, fallback - 3.0, point.z),
		collision_mask,
		[get_rid()]
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return hit.position.y if not hit.is_empty() else fallback


## Mossa 8: from a sprint, drop low and slide.
func _start_slide() -> void:
	_slide_dir = facing()
	_slide_dir.y = 0.0
	_slide_dir = _slide_dir.normalized()
	_slide_start_speed = maxf(Vector3(velocity.x, 0.0, velocity.z).length(), stats.walk_speed)
	_set_body_height(stats.slide_height)
	Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.DUST, 0.0)
	_set_state(State.SLIDE)


func _process_slide(_delta: float) -> void:
	var t := clampf(_state_time / stats.slide_time, 0.0, 1.0)
	var speed := lerpf(_slide_start_speed, stats.slide_end_speed, t)
	velocity.x = _slide_dir.x * speed
	velocity.z = _slide_dir.z * speed
	var room := _has_headroom()
	if input.jump_pressed and room and is_on_floor():
		_set_state(State.MOVE)
		velocity.y = stats.jump_velocity
	elif t >= 1.0 and room:
		_set_state(State.MOVE)


func _has_headroom() -> bool:
	return TraversalProbe.has_headroom(
		get_world_3d().direct_space_state,
		global_position,
		_stand_height,
		collision_mask,
		[get_rid()]
	)


func _set_body_height(height: float) -> void:
	var capsule := body_shape.shape as CapsuleShape3D
	capsule.height = height
	body_shape.position.y = height * 0.5


## Mossa 10: climbs on surfaces marked for it (I-52).
func _start_climb(obstacle: TraversalProbe.Obstacle) -> void:
	_climb_normal = obstacle.normal
	_climb_time = 0.0
	visual.rotation.y = MovementMath.yaw_of(-_climb_normal)
	velocity = Vector3.ZERO
	_set_state(State.CLIMB)


func _process_climb(delta: float) -> void:
	_climb_time += delta
	if is_resting_on_hold():
		grip = minf(grip + stats.climb_grip_regen * delta, stats.climb_grip)
	elif _climb_time > stats.climb_free_time:
		grip = maxf(grip - delta, 0.0)
	var right := (-_climb_normal).cross(Vector3.UP).normalized()
	var climb_up := -input.move.y
	velocity = (Vector3.UP * climb_up + right * input.move.x) * stats.climb_speed
	velocity -= _climb_normal * 0.5
	if input.jump_pressed:
		velocity = _climb_normal * stats.climb_jump_back + Vector3.UP * stats.climb_jump_up
		_set_state(State.MOVE)
		return
	if grip <= 0.0 or input.dodge_pressed:
		velocity = _climb_normal
		_set_state(State.MOVE)
		return
	var wall := _scan(-_climb_normal)
	if wall.found and wall.has_top and wall.height <= stats.ledge_max_height and climb_up > 0.0:
		_start_ledge(wall)
	elif not wall.found or not wall.climbable:
		_set_state(State.MOVE)
	elif climb_up < 0.0 and is_on_floor():
		_set_state(State.MOVE)


## True while Wren overlaps a rest hold (an Area3D in group "climb_rest").
func is_resting_on_hold() -> bool:
	for node in get_tree().get_nodes_in_group(&"climb_rest"):
		var area := node as Area3D
		if area != null and area.overlaps_body(self):
			return true
	return false


## Mossa 5: what a touchdown does after a fall of [param height] metres.
func _on_touchdown(height: float) -> void:
	if state == State.CLIMB:
		return
	grip = stats.climb_grip
	if height > stats.fall_damage_height:
		health.spend((height - stats.fall_damage_height) * stats.fall_damage_per_metre)
	if state != State.MOVE or height < stats.roll_fall_height or health.current <= 0.0:
		return
	var dir := MovementMath.camera_relative(input.move, camera_yaw)
	if dir.length_squared() > 0.01 or _dodge_buffer_left > 0.0:
		_dodge_dir = dir.normalized() if dir.length_squared() > 0.01 else facing()
		_dodge_buffer_left = 0.0
		_set_state(State.ROLL)
	else:
		_set_state(State.LAND_HARD)


func _process_roll(_delta: float) -> void:
	var t := _state_time / stats.dodge_time
	var speed := lerpf(stats.sprint_speed, stats.walk_speed, clampf(t, 0.0, 1.0))
	velocity.x = _dodge_dir.x * speed
	velocity.z = _dodge_dir.z * speed
	if _state_time >= stats.dodge_time:
		_set_state(State.MOVE)


func _process_hard_landing(delta: float) -> void:
	velocity.x = move_toward(velocity.x, 0.0, stats.acceleration * delta)
	velocity.z = move_toward(velocity.z, 0.0, stats.acceleration * delta)
	if _state_time >= stats.hard_landing_time:
		_set_state(State.MOVE)


## The pole takes on gold with each charge level (mossa 14).
func _tint_weapon(level: int) -> void:
	var overlay: StandardMaterial3D = null
	if level > 0:
		overlay = StandardMaterial3D.new()
		overlay.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		overlay.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		var strength := float(level) / maxf(float(_heavy_attack.charge_levels), 1.0)
		overlay.albedo_color = Color(0.95, 0.72, 0.25, 0.25 + 0.5 * strength)
	for node in weapon_pivot.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).material_overlay = overlay
