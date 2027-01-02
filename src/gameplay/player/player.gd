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
## The melee weapon came to hand or went back to its place on her.
signal weapon_drawn_changed(drawn: bool)
## Formula progress 0-1 while it is spoken; -1 when it stops or completes.
signal formula_progress(ratio: float)
## Touched the ground after being airborne, falling at `fall_speed` m/s.
signal landed(fall_speed: float)
## A melee attack began (every combo step), for animation and effects.
signal attack_started(attack: AttackData)
## Charge level of a held heavy attack changed (0 when the charge ends).
signal charge_level_changed(level: int)
## A dodge slipped a hit at the last moment (mossa 27): the I-48 window opens.
signal perfect_dodge
## Wren bowed (a tale action: the kappa must bow back).
signal bowed
## A quick tool's gesture landed (mosse 28-31).
signal tool_used(slot: int, tool: QuickToolData)
## A sling stone left Wren's hand (quick or aimed).
signal stone_thrown(stone: SlingStone)

## States after SKID are the traversal moves (piano del moveset, mosse 5-10):
## VAULT and LEDGE drive the body along a path, CLIMB moves on a marked wall,
## SLIDE runs low, ROLL and LAND_HARD follow a high fall, WORK keeps both hands on a machine.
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
	AIM,
	TOOL,
	BOW,
	WORK,
}
enum Queued { NONE, LIGHT, HEAVY, GUARD }

## Body, hands and clips from before the realistic Wren. Read from disk only without her: a
## preload here, or a link in player.tscn, would keep it all in video memory unseen.
const OLD_BODY := "res://src/gameplay/player/old_body.tscn"

@export var stats: PlayerStats
@export var read_device_input := true

## Set by the level (water, mud): scales walk and sprint speed. 1.0 means no change.
var environment_speed_scale := 1.0
## Set by the level: false while wading, where sprinting is not allowed.
var sprint_allowed := true
## Set by the level: height of the water surface under Wren, NAN on dry ground.
var water_surface_y := NAN
var water := PlayerWater.new()
## Set by the level: true on a road Wren has walked before (D-062).
var on_known_road := false
## Sprint speed on a known road (m/s) and seconds to reach it, set by the level.
var road_speed := 0.0
var road_ramp := 0.6
## How far into the road speed she is, 0 (sprint) to 1.
var road_blend := 0.0

var state := State.MOVE
var input := PlayerInput.new()
## Yaw the movement is relative to. Updated from the camera rig.
var camera_yaw := 0.0
var weapon_index := 0
## Wren goes about with free hands: the weapon comes out only when the player
## asks, with the toggle or by attacking or guarding, never on its own.
var weapon_drawn := false:
	set(value):
		if value != weapon_drawn:
			weapon_drawn = value
			weapon_drawn_changed.emit(value)
## Seconds of grip left on a long climb (I-47).
var grip := 0.0
## Vault, ledge, slide, climb and landings (mosse 5-10).
var traversal := PlayerTraversal.new(self)
## Bait, smoke, offering and bandage slots (I-51).
var belt: QuickToolBelt
## Sling ammunition and the kind loaded now.
var pouch: SlingPouch
## Uses the belt's tools (mosse 28-31).
var tools := PlayerTools.new(self)
## Both hands on a machine: a crank, a windlass.
var work := PlayerWork.new(self)
## Keeps her low, and up again where there is room.
var crouch := PlayerCrouch.new(self)
## Aims and shoots the sling or the bow (mosse 20-21).
var shooter := PlayerShooter.new(self)

## The realistic body and its moves; null with the old one.
var real_wren: RealWren
## Where she comes back after a fall, away from a fight.
var spawn_point := Transform3D.IDENTITY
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
var _counter_attack: AttackData
var _page_strike: AttackData
var _counter_left := 0.0
var _perfect_left := 0.0
var _dodge_time := 0.25
var _dodge_iframes := 0.2
var _dodge_speed := 15.0
var _charge_open := false
var _charge_held := 0.0
var _charge_level := 0
var _dodge_attack_left := 0.0
var _sweep_queued := false
var _attack: AttackData
var _combo_index := 0
var _queued := Queued.NONE
var _hit_active := false
var _knockback := Vector3.ZERO
var _pose_tween: Tween
var _formula_target: Node3D
var _was_on_floor := true
var _sprinting := false
var _skid_dir := Vector3.ZERO
var _last_yaw := 0.0
var _air_peak_y := 0.0
var _dodge_buffer_left := 0.0
var _presses := PressBuffer.new()
var _restart := FightRestart.new()
var _veil := InkVeil.new()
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
@onready var skills: ActiveSkills = $ActiveSkills
@onready var passage_caster: PassageCaster = get_node_or_null("PassageCaster")
## Animated body (mannequin); null keeps the placeholder capsule poses.
@onready var body: Node3D = get_node_or_null("Visual/Body3D")
@onready var body_shape: CollisionShape3D = $CollisionShape3D
@onready var trail: WeaponTrail = get_node_or_null("WeaponTrail")


func _notification(what: int) -> void:
	# As soon as the scene is made: the nodes that use the body look for it in their _ready.
	if what == NOTIFICATION_SCENE_INSTANTIATED:
		_choose_body()


func _ready() -> void:
	if RealWren.enabled():
		stats = RealWren.fit_stats(stats)
	spawn_point = global_transform
	add_child(_veil)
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
	belt = QuickToolBelt.new(stats.quick_tools)
	pouch = SlingPouch.new(stats.sling_ammo)
	_air_peak_y = global_position.y
	_mount_weapon()
	equip(0)
	if RealWren.enabled() and body != null:
		real_wren = RealWren.new(self)
		add_child(real_wren)


## Visual/Body3D is an empty node that carries the lean and the squash. The old body takes
## its place when she is the Wren in play; the realistic one is added by RealWren.
func _choose_body() -> void:
	var place := get_node_or_null("Visual/Body3D") as Node3D
	var animator := get_node_or_null("PlayerAnimator") as PlayerAnimator
	if place == null or animator == null:
		return
	if RealWren.enabled():
		animator.free()
		return
	var old := (load(OLD_BODY) as PackedScene).instantiate() as Node3D
	old.transform = place.transform
	place.replace_by(old)
	place.free()
	old.name = "Body3D"
	animator.animation_player = old.get_node("AnimationPlayer")
	var rig := $EquipmentRig as EquipmentRig
	rig.skeleton = old.get_node("Rig/Skeleton3D")
	rig.hand_mount = $Visual/WeaponPivot
	rig.placeholder = $Visual/WeaponPivot/PoleMesh


func _physics_process(delta: float) -> void:
	if read_device_input:
		input.skills_armed = skills.armed()
		input.read_device(delta)
		if RealWren.enabled():
			RealWren.mute(input)
	if camera_rig != null:
		camera_yaw = camera_rig.yaw
	_state_time += delta
	_dodge_cooldown_left = maxf(_dodge_cooldown_left - delta, 0.0)
	_dodge_buffer_left = maxf(_dodge_buffer_left - delta, 0.0)
	_presses.tick(delta)
	if state != State.DEAD:
		var safe := is_on_floor() and state == State.MOVE
		_restart.track(global_transform, safe, is_in_combat(), delta)
	if state == State.MOVE:
		_presses.replay(input)
	else:
		_presses.store(input, stats.input_buffer)
	if real_wren != null:
		real_wren.hold_blow(input)
	_dodge_attack_left = maxf(_dodge_attack_left - delta, 0.0)
	_counter_left = maxf(_counter_left - delta, 0.0)
	_perfect_left = maxf(_perfect_left - delta, 0.0)
	tools.tick(delta)
	if state != State.DEAD:
		_handle_lock_on()
		if input.sling_ammo_pressed:
			shooter.pouch().cycle()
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
			traversal.process_path(delta)
		State.SLIDE:
			traversal.process_slide(delta)
		State.CLIMB:
			traversal.process_climb(delta)
		State.ROLL:
			traversal.process_roll(delta)
		State.LAND_HARD:
			traversal.process_hard_landing(delta)
		State.AIM:
			shooter.process(delta)
		State.TOOL:
			tools.process(delta)
		State.WORK:
			work.process()
		State.BOW:
			velocity = MovementMath.approach(velocity, Vector3.ZERO, stats.acceleration, delta)
			if _state_time >= stats.bow_time:
				_set_state(State.MOVE)
	if traversal.moves_by_physics():
		_apply_gravity(delta)
		var fall_speed := -velocity.y
		PlayerStepUp.apply(self, delta)
		water.slide(self)
		_check_landing(fall_speed)
	_update_lean(delta)
	if camera_rig != null:
		camera_rig.aiming = is_aiming()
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
	_counter_attack = _build_optional(weapon, family.counter_move, null)
	_page_strike = _build_optional(weapon, family.page_strike_move, null)
	shooter.equip(weapon)
	if trail != null:
		trail.fit(weapon.get_trail_span())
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
	return state == State.DODGE and _state_time < _dodge_iframes


## True while the perfect-dodge window (I-48) is open.
func is_perfect_window_open() -> bool:
	return _perfect_left > 0.0


## True while a light becomes the counter (after a parry or perfect dodge).
func can_counter() -> bool:
	return _counter_left > 0.0 and _counter_attack != null


## Creatures drop Wren as a target while Wren has faded.
func is_targetable_by_creatures() -> bool:
	return state != State.DEAD and not SmokeCloud.hides(get_tree(), global_position)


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
	if is_invulnerable() or (info.jumpable and not is_on_floor()):
		if _state_time <= stats.close_dodge_window and is_invulnerable():
			_on_perfect_dodge()
		return false
	var assist := GameSession.accessibility
	info.amount *= assist.damage_taken_scale * tools.tonic.factor("damage_taken")
	var window := stats.parry_window * assist.parry_window_scale
	match Guard.resolve(guard_time(), window, facing(), info.direction, info.parryable):
		Guard.Result.PARRY:
			info.parried = true
			flow.add(stats.flow_on_parry)
			_counter_left = stats.counter_window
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


## Nearest creature in reach that can be written back, or null (HUD prompt and formula).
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


## Puts Wren back with full Ink and stamina: near the fight she lost (I-158),
## at the spawn point otherwise.
func respawn() -> void:
	global_transform = _restart.point_or(spawn_point)
	reset_physics_interpolation()
	velocity = Vector3.ZERO
	crouch.stand()
	health.reset()
	stamina.configure(stats)
	_set_state(State.MOVE)


func _handle_lock_on() -> void:
	if input.lock_on_pressed:
		var view := camera_rig.forward() if camera_rig != null else facing()
		lock_on.toggle(view)
	if input.lock_cycle != 0:
		lock_on.cycle(input.lock_cycle)


## True while a buffered press can still fire.
func has_buffered_press() -> bool:
	return _presses.has_press()


func _process_move(delta: float) -> void:
	var on_floor := is_on_floor()
	_coyote_left = stats.coyote_time if on_floor else maxf(_coyote_left - delta, 0.0)
	_jump_buffer_left = maxf(_jump_buffer_left - delta, 0.0)
	if input.jump_pressed:
		_jump_buffer_left = stats.jump_buffer

	crouch.update(_coyote_left > 0.0)
	var dir := MovementMath.camera_relative(input.move, camera_yaw)
	var moving := dir.length_squared() > 0.01
	var may_sprint := on_floor and sprint_allowed and not crouch.is_low
	var sprinting := input.sprint and moving and may_sprint and _pay_sprint(delta)
	if sprinting and not _sprinting:
		Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.DUST, 0.0)
	_sprinting = sprinting
	if not sprinting:
		road_blend = 0.0
	if camera_rig != null:
		camera_rig.sprinting = sprinting
	if not crouch.is_low and traversal.try_start(dir, on_floor):
		return
	if on_floor and moving and _should_skid(dir):
		_skid_dir = dir.normalized()
		_set_state(State.SKID)
		return
	var pace := stats.stroll_speed if input.walking else stats.walk_speed
	if crouch.is_low:
		pace = stats.crouch_speed
	var speed := (_sprint_speed(sprinting, delta) if sprinting else pace) * environment_speed_scale
	var accel := stats.acceleration * (1.0 if on_floor else stats.air_control)
	velocity = MovementMath.approach(velocity, dir * speed, accel, delta)
	_update_facing(dir, sprinting, delta)

	if input.switch_weapon_pressed:
		equip(weapon_index + 1)
	if input.weapon_toggle_pressed:
		weapon_drawn = not weapon_drawn
	var jumps := _jump_buffer_left > 0.0 and _coyote_left > 0.0 and crouch.stand()
	if jumps and stamina.spend(stats.jump_cost):
		velocity.y = stats.jump_velocity
		_jump_buffer_left = 0.0
		_coyote_left = 0.0
	elif not on_floor:
		if input.dodge_pressed:
			_dodge_buffer_left = stats.landing_roll_buffer
		elif (input.attack_light_pressed or input.attack_heavy_pressed) and _air_attack != null:
			_start_attack(_air_attack, -1)
		return
	elif input.dodge_pressed and sprinting and _may_slide():
		traversal.start_slide()
	elif input.dodge_pressed and _dodge_cooldown_left <= 0.0:
		_try_dodge(dir)
	elif shooter.wants_to_start():
		shooter.start()
	elif input.skill_slot >= 0:
		_use_skill(input.skill_slot)
	elif input.attack_light_pressed and _page_strike != null and _stunned_near() != null:
		_start_attack(_page_strike, -1)
	elif input.attack_light_pressed and can_counter():
		_start_attack(_counter_attack, -1)
	elif input.attack_light_pressed and _dodge_attack_left > 0.0:
		_start_attack(_dodge_attack, -1)
	elif input.attack_light_pressed and sprinting:
		_start_attack(_running_attack, -1)
	elif input.attack_light_pressed:
		_start_attack(_light_attacks[0], 0)
	elif input.attack_heavy_pressed:
		_start_attack(_heavy_attack, -1)
	elif input.bow_pressed:
		_set_state(State.BOW)
		bowed.emit()
	elif input.tool_pressed >= 0 and belt.can_use(input.tool_pressed):
		tools.start(input.tool_pressed)
	elif input.passage_pressed and passage_caster != null:
		passage_caster.try_cast()
	elif input.interact_held and formula_candidate() != null:
		_formula_target = formula_candidate()
		_set_state(State.FORMULA)
	elif input.block_held:
		weapon_drawn = true
		_set_state(State.BLOCK)


## The sprint, faster on a known road while no creature is after her and she is dry.
func _sprint_speed(sprinting: bool, delta: float) -> float:
	var fast := sprinting and on_known_road and environment_speed_scale >= 1.0
	fast = fast and road_speed > stats.sprint_speed and not is_in_combat()
	road_blend = move_toward(road_blend, 1.0 if fast else 0.0, delta / maxf(road_ramp, 0.01))
	return lerpf(stats.sprint_speed, maxf(road_speed, stats.sprint_speed), road_blend)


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


## A slide needs its time in the stats and no locked target.
func _may_slide() -> bool:
	return stats.slide_time > 0.0 and not lock_on.is_locked()


func _try_dodge(move_dir: Vector3) -> void:
	if not crouch.stand():
		return
	# Side step near a locked creature, long roll in the open (mosse 25-26).
	var step := lock_on.is_locked()
	var cost := stats.dodge_cost if step else stats.roll_cost
	if skills.dance_left <= 0.0 and not stamina.spend(cost):
		return
	_dodge_time = stats.dodge_time if step else stats.roll_time
	_dodge_iframes = stats.dodge_iframes if step else stats.roll_iframes
	var assisted := _dodge_iframes * GameSession.accessibility.dodge_window_scale
	_dodge_iframes = minf(assisted, _dodge_time)
	var distance := stats.dodge_distance if step else stats.roll_distance
	# Speed eases out as (1 - t^2), which covers 2/3 of speed * time.
	_dodge_speed = 1.5 * distance / _dodge_time
	Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.INK, 0.0)
	# No input: step back, as in most action games.
	_dodge_dir = (
		move_dir.normalized() if move_dir.length_squared() > 0.01 else facing() * stats.still_dodge
	)
	_presses.clear_dodge()
	_set_state(State.DODGE)


func _process_dodge(_delta: float) -> void:
	if input.attack_light_pressed:
		_sweep_queued = true
	var t := minf(_state_time / _dodge_time, 1.0)
	# Ease out: fast start, slower end.
	var speed := _dodge_speed * (1.0 - t * t)
	velocity.x = _dodge_dir.x * speed
	velocity.z = _dodge_dir.z * speed
	if _state_time >= _dodge_time:
		_dodge_cooldown_left = stats.dodge_cooldown
		_dodge_attack_left = stats.dodge_attack_window
		_set_state(State.MOVE)
		if _sweep_queued and is_on_floor():
			_start_attack(_dodge_attack, -1)


func _start_attack(attack: AttackData, combo_index: int) -> void:
	if not crouch.stand() or not stamina.spend(attack.stamina_cost):
		return
	weapon_drawn = true
	_attack = attack
	_combo_index = combo_index
	_queued = Queued.NONE
	_presses.clear_attack()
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
	elif input.block_pressed:
		_queued = Queued.GUARD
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
		hitbox.activate(_with_window_bonus(a))
		if a.page_strike and camera_rig != null:
			camera_rig.focus(0.4)
		if trail != null:
			trail.start(a.trail_color, a.trail_life)
	elif _hit_active and _state_time >= active_end:
		_hit_active = false
		hitbox.deactivate()
		if trail != null:
			trail.stop()

	# Lights can be cut by a dodge once the hit is over; heavies commit (I-49).
	var dodge_wanted := input.dodge_pressed or _presses.dodge_waiting()
	if a.cancel_into_dodge and _state_time >= active_end and dodge_wanted:
		_try_dodge(MovementMath.camera_relative(input.move, camera_yaw))
		if state == State.DODGE:
			return
	# The guard cuts a light the same way (I-159).
	if a.cancel_into_dodge and _state_time >= active_end and _queued == Queued.GUARD:
		if input.block_held:
			_set_state(State.BLOCK)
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
	# The tail of a light's recovery gives way to the stick (heavies commit).
	var move_cancel_at := active_end + a.recovery * (1.0 - stats.move_cancel_fraction)
	if (
		a.cancel_into_dodge
		and _queued == Queued.NONE
		and _state_time >= move_cancel_at
		and input.move.length() > 0.2
	):
		_set_state(State.MOVE)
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


## Hold to speak the formula: 2 s standing still; letting go or a hit (HURT) interrupts.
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
		traversal.on_touchdown(_air_peak_y - global_position.y)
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
	var skip := input.jump_pressed and _state_time >= stats.respawn_skip_after
	if (_state_time >= stats.respawn_delay or skip) and not _veil.is_busy():
		_veil.sweep(respawn)


## Aim charge 0-1 of the sling or the bow.
func sling_charge() -> float:
	return shooter.charge()


## True while Wren aims over the shoulder.
func is_aiming() -> bool:
	return shooter.is_aiming()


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
	if state == State.CLIMB or water.rests(self):
		return
	var scale := stats.fall_gravity_scale if velocity.y < 0.0 else 1.0
	velocity.y -= _gravity * water.weighs(scale) * delta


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
	if not new_state in [State.MOVE, State.HURT, State.DEAD]:
		crouch.stand()
	if state == State.SLIDE and new_state != State.SLIDE:
		traversal.set_body_height(_stand_height)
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


func _on_hit_confirmed(info: DamageInfo) -> void:
	flow.add(stats.flow_on_hit)
	if _attack != null and _attack.page_strike:
		var at: Vector3 = global_position
		if info.target is Node3D:
			at = (info.target as Node3D).global_position
		Feedback.emit(Feedback.Tier.LARGE, at + Vector3.UP, Feedback.GOLD, -1.0)


## Seconds of dodge left in the current dodge's shape (step or roll).
func dodge_duration() -> float:
	return _dodge_time


## True for the short side step (locked on), false for the long roll (mosse 25-26).
func dodge_is_step() -> bool:
	return is_equal_approx(_dodge_time, stats.dodge_time)


## The dodge direction seen from Wren: x = right, y = forward.
func dodge_local_direction() -> Vector2:
	var fwd := facing()
	fwd.y = 0.0
	fwd = fwd.normalized()
	var right := fwd.cross(Vector3.UP)
	return Vector2(_dodge_dir.dot(right), _dodge_dir.dot(fwd))


func _on_perfect_dodge() -> void:
	flow.add(stats.flow_on_close_dodge)
	# The window restarts, it never stacks (piano del moveset, regola 3).
	_perfect_left = stats.perfect_window
	_counter_left = stats.counter_window
	perfect_dodge.emit()
	Feedback.emit(Feedback.Tier.MEDIUM, global_position + Vector3.UP, Feedback.GOLD, 0.0)


## Inside the I-48 window the attack hits the marked part harder.
func _with_window_bonus(attack: AttackData) -> AttackData:
	if _perfect_left <= 0.0:
		return attack
	var copy: AttackData = attack.duplicate()
	copy.marked_bonus = stats.perfect_part_bonus
	return copy


func _use_skill(slot: int) -> void:
	var blow := skills.take(slot, current_weapon(), _weapon_stats, flow)
	if blow != null:
		_start_attack(blow, -1)


func _stunned_near() -> Node3D:
	return ActiveSkills.stunned_near(self, stats.page_strike_range)


func _pay_sprint(delta: float) -> bool:
	if stats.sprint_free_out_of_combat and not is_in_combat():
		return true
	return stamina.drain(stats.sprint_cost_per_second, delta)


## True while Wren overlaps a rest hold on a climb (I-47).
func is_resting_on_hold() -> bool:
	return traversal.is_resting_on_hold()


## The pole takes on gold with each charge level (mossa 14).
func _tint_weapon(level: int) -> void:
	WeaponVisual.tint(weapon_pivot, float(level) / maxf(float(_heavy_attack.charge_levels), 1.0))
