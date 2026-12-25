## A creature of the Bestiary in the world: body, Resolve, attacks and senses.
##
## The behaviour tree (LimboAI BTPlayer child) decides; this script executes:
## moving, turning, the attack timeline (windup with telegraph, aim cutoff,
## active hitbox, recovery), stun and yielding. Phase changes wait for the
## end of an attack. Creatures never die (design section 3).
class_name Creature
extends CharacterBody3D

signal attack_started(attack: AttackData)
signal phase_changed(phase: int)
## The aggro bellow begins; it lasts `duration` seconds.
signal roar_started(duration: float)
## The aggro bellow, once per encounter.
signal roared
## The formula was spoken and the creature went back onto its page.
signal catalogued

const TELL_SHADER := preload("res://src/vfx/creature_tell.gdshader")
const TELL_LIVING_SHADER := preload("res://src/vfx/creature_tell_living.gdshader")
const TELEGRAPH_PARRYABLE := Color(1.0, 0.97, 0.85)
const TELEGRAPH_DODGE := Color(0.6, 0.02, 0.06)
## Opacity of the tell glow laid over a 3D model.
const TELL_OVERLAY_ALPHA := 0.9
const LAYER_WORLD := 1
## Metres above and below the feet where a creature in the air looks for the ground.
const GROUND_PROBE_UP := 1.5
const GROUND_PROBE_DOWN := 30.0
const GROUND_SLACK := 0.1
## Metres the body gives way under a light and a heavy blow.
const FLINCH_LIGHT := 0.14
const FLINCH_HEAVY := 0.28
## How much the body contracts, as a part of its size.
const CLENCH_LIGHT := 0.05
const CLENCH_HEAVY := 0.1
## Cracked posture: degrees of head-low pitch, sway and breaths per second.
const CRACKED_PITCH := 10.0
const CRACKED_SWAY := 2.0
const CRACKED_BREATH_HZ := 1.6
## A tired creature walks slower.
const CRACKED_PACE := 0.65
## Seconds to sink into the cracked posture and to rise out of it.
const CRACKED_EASE := 0.6
## How hard an attack that travels throws the body forward and brakes it, m/s2.
const LUNGE_RATE := 50.0
## Closer than this to its goal the body goes straight at it, whichever way it looks.
const CLOSE := 1.0
## How far ahead of its solid nose a charge strikes: less, and it would only shove.
const CHARGE_LEAD := 0.9
## Seconds before and after the blow lands in which the body throws itself into it.
const STEP_IN_LEAD := 0.1
const STEP_IN_FOLLOW := 0.2
## Share of the reach the target may be at for a step to still have room.
const STEP_IN_ROOM := 0.62

@export var data: CreatureData
## Windups at least this long count as charged: a sling stone breaks them.
@export var interruptible_windup: float = 0.6
## Metres from which the creature smells bait; 0 ignores bait (mossa 28).
@export var bait_smell_range: float = 0.0
## Patrol route. Empty means the creature idles where it starts.
@export var patrol_points: Array[Node3D] = []

@export_group("Weight")
## How fast the body gathers speed and loses it, m/s2: nothing this big starts or stops
## in one frame.
@export var speed_up: float = 11.0
@export var slow_down: float = 17.0

@export_group("First encounter")
## Extra seconds of white tell on parryable moves until Wren's first parry
## (onboarding-15-minuti.md, section 3: +0.3 s the first time).
@export var first_parry_extra_windup: float = 0.0
## When it beats Wren for the first time ever, it runs back to its lair
## and gets its Resolve back, instead of standing over her (I-92, I-33).
@export var flee_on_first_defeat := false

@export_group("Study clues")
## Page line written the first time Wren comes within `smell_radius`.
@export var smell_line: StringName
@export var smell_radius: float = 7.0
## Page line written when Wren hears the aggro roar.
@export var roar_line: StringName
@export var hearing_range: float = 30.0
## Seconds the aggro roar lasts; 0 keeps the roar task's own value.
@export var roar_duration: float = 0.0

## True when a CreatureAnimator plays skeletal clips: the placeholder tilt
## and sink for stun and yield are then skipped.
var animated := false
var phase := 1
var home := Vector3.ZERO
var current_attack: AttackData
## The last attack started: the next one is a different one.
var last_attack: AttackData
## Draws the attacks. Tests seed it.
var rng := RandomNumberGenerator.new()
var cooldowns: Dictionary[StringName, float] = {}
## Seconds added to the running attack's tell (slower first parry).
var extra_windup := 0.0
## Set by the CreatureAnimator when the rig has its own exhausted loops.
var has_tired_clips := false
## Seconds before the running attack strikes; negative once it has, or with
## no attack.
var strike_in := -1.0

## The body's pose memory, or null: overlays laid on the skin must be dressed with it.
var living: LivingBody
var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
## Ground velocity the brain asks for; the body gets there at its own rate.
var _drive := Vector3.ZERO
var _attack_time := -1.0
var _hit_active := false
## Metres of the step into the blow: all of it, and what is already done.
var _step_in := 0.0
var _stepped := 0.0
var _speed_scale := 1.0
var _clue_timer := 0.0
var _ink_telling := false
var _cracked_time := 0.0
var _flinch: Tween
var _clench_tween: Tween
var _rest_scale := Vector3.ONE
var _cracked_blend := 0.0

@onready var resolve: ResolveComponent = $ResolveComponent
@onready var hitbox: Hitbox = $Visual/Hitbox
@onready var hitbox_shape: CollisionShape3D = $Visual/Hitbox/CollisionShape3D
@onready var visual: Node3D = $Visual
@onready var bt_player: BTPlayer = $BTPlayer
## Solid front of a long body: it turns with the model, so nothing walks into
## the head. Optional.
@onready var _snout: CollisionShape3D = get_node_or_null("SnoutShape")
@onready var _snout_rest: Vector3 = _snout.position if _snout != null else Vector3.ZERO
## Solid shape of the body. Only the visual turns, so a long box must be turned with it.
@onready var _body_shape: CollisionShape3D = get_node_or_null("CollisionShape3D")
@onready var _long_body := _body_shape != null and _body_shape.shape is BoxShape3D
@onready var _tell_material: Material = _find_tell_material()


func _ready() -> void:
	home = global_position
	add_to_group(LockOn.GROUP)
	resolve.configure(data)
	var model := get_node_or_null("Visual/Model") as Node3D
	if model != null:
		CreatureInk.apply(model)
		CreaturePaint.apply(model)
		if data.living_flesh:
			living = LivingBody.attach(model, self)
			if living != null:
				living.tune(data.living_give, data.living_muscle, data.living_frequency)
				if _tell_material is ShaderMaterial:
					living.dress(_tell_material, TELL_LIVING_SHADER)
	resolve.posture_broken.connect(_on_posture_broken)
	resolve.held.connect(cancel_attack)
	resolve.yielded.connect(_on_yielded)
	resolve.damaged.connect(_on_damaged_interrupt)
	resolve.damaged.connect(_on_damaged_flinch)
	add_child(HitReaction.new())
	Events.actor_died.connect(_on_actor_died)
	if bt_player.behavior_tree == null:
		bt_player.behavior_tree = CreatureBrain.build_hunter()


func _physics_process(delta: float) -> void:
	if _snout != null:
		_snout.position = _snout_rest.rotated(Vector3.UP, visual.rotation.y)
	if _long_body:
		_body_shape.rotation.y = visual.rotation.y
	for id in cooldowns:
		cooldowns[id] = maxf(cooldowns[id] - delta, 0.0)
	_check_clues(delta)
	_show_posture(delta)
	if is_attacking():
		_step_attack(delta)
	else:
		_update_phase()
	if not is_on_floor():
		_fall(delta)
	_gather_speed(delta)
	move_and_slide()


## Brings the ground speed towards what the brain asks for.
func _gather_speed(delta: float) -> void:
	var flat := Vector2(velocity.x, velocity.z)
	var wanted := Vector2(_drive.x, _drive.z)
	var rate := speed_up if wanted.length() > flat.length() else slow_down
	if is_attacking() and current_attack.travel_speed > 0.0:
		rate = LUNGE_RATE
	flat = flat.move_toward(wanted, rate * delta)
	velocity.x = flat.x
	velocity.z = flat.y


## Sets the ground velocity at once: leaps and landings, which carry their own weight.
func _set_drive(way: Vector3) -> void:
	_drive = Vector3(way.x, 0.0, way.z)
	velocity.x = way.x
	velocity.z = way.z


## Falls only towards a ground that is there. The terrain has collision just around Wren: a
## creature far from her would drop through the land and be gone when she arrives.
func _fall(delta: float) -> void:
	var from := global_position + Vector3.UP * GROUND_PROBE_UP
	var query := PhysicsRayQueryParameters3D.create(
		from, global_position + Vector3.DOWN * GROUND_PROBE_DOWN, LAYER_WORLD
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		velocity.y = 0.0
		return
	var ground: float = (hit["position"] as Vector3).y
	if ground > global_position.y + GROUND_SLACK:
		# It wandered under the land while the ground was away.
		global_position.y = ground
		velocity.y = 0.0
		return
	velocity.y -= _gravity * delta


## Lock-on point: chest height.
func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * 1.0


## Lock-on stays available; a yielded creature is still on screen.
func is_targetable() -> bool:
	return true


## Flat forward direction (-Z of the visual).
func facing() -> Vector3:
	return -visual.global_basis.z


## Moves toward `point` at `speed` (walk/run), turning to face it. It goes the way it looks:
## with the goal behind it, it turns first instead of sliding sideways.
func move_toward_point(point: Vector3, speed: float, delta: float) -> void:
	var to := point - global_position
	to.y = 0.0
	if to.length() < 0.1:
		stop()
		return
	var dir := to.normalized()
	var pace := _speed_scale * (CRACKED_PACE if resolve.is_cracked() else 1.0)
	var ahead := clampf(facing().dot(dir) * 1.3 - 0.3, 0.0, 1.0)
	var way := dir if to.length() < CLOSE else facing()
	_drive = way * speed * pace * ahead
	face(point, delta)


## Turns toward `point` at the creature's turn speed.
func face(point: Vector3, delta: float, speed_scale := 1.0) -> void:
	var to := point - global_position
	to.y = 0.0
	if to.length_squared() < 0.001:
		return
	visual.rotation.y = MovementMath.turn_toward(
		visual.rotation.y, MovementMath.yaw_of(to), data.turn_speed * speed_scale, delta
	)


## Asks the body to stand; it brakes at its own rate.
func stop() -> void:
	_drive = Vector3.ZERO


## Flat distance to a node.
func distance_to(node: Node3D) -> float:
	var d := node.global_position - global_position
	d.y = 0.0
	return d.length()


## True if `node` is within sight range and field of view.
func can_see(node: Node3D) -> bool:
	if distance_to(node) > data.sight_range:
		return false
	var to := node.global_position - global_position
	to.y = 0.0
	return rad_to_deg(facing().angle_to(to.normalized())) <= data.sight_angle * 0.5


## Starts `attack`. Returns false while another attack runs.
func start_attack(attack: AttackData) -> bool:
	if is_attacking() or resolve.is_incapacitated() or resolve.has_yielded():
		return false
	current_attack = attack
	last_attack = attack
	_attack_time = 0.0
	strike_in = attack.windup
	extra_windup = 0.0
	if attack.parryable and not GameSession.onboarding.first_parry_done:
		extra_windup = first_parry_extra_windup
	_hit_active = false
	var box := hitbox_shape.shape as BoxShape3D
	if box != null:
		var charges := attack.travel_speed > 0.0
		box.size.z = _nose() + CHARGE_LEAD if charges else maxf(attack.reach, 1.0)
		hitbox_shape.position.z = -box.size.z * 0.5
	_stepped = 0.0
	_step_in = 0.0
	# A low sweep is told by the ink on the ground, not by a tint on the body.
	_ink_telling = attack.jumpable
	if attack.jumpable:
		if not has_node(^"LowSweepMark"):
			add_child(LowSweepMark.new())
	else:
		_set_tell(attack.parryable, true)
	attack_started.emit(attack)
	return true


## Metres from the middle of the body to the front of what is solid in it.
func _nose() -> float:
	var front := 0.9
	if _snout != null:
		var ball := _snout.shape as SphereShape3D
		front = maxf(front, absf(_snout_rest.z) + (ball.radius if ball != null else 0.5))
	return front


func is_attacking() -> bool:
	return _attack_time >= 0.0


## How far a low sweep's windup has come, 0 to 1; negative when none is coming.
func low_sweep_progress() -> float:
	if not is_attacking() or not current_attack.jumpable or _hit_active:
		return -1.0
	var windup := extra_windup + current_attack.windup
	if _attack_time >= windup:
		return -1.0
	return clampf(_attack_time / maxf(windup, 0.01), 0.0, 1.0)


## Ends the current attack at once (stun, parry, yield).
func cancel_attack() -> void:
	if current_attack != null and is_attacking():
		_start_cooldown(current_attack)
	_attack_time = -1.0
	strike_in = -1.0
	_hit_active = false
	hitbox.deactivate()
	_set_tell(true, false)
	stop()


## Called by Wren's guard on a parry: posture damage and a broken attack.
func on_parried(_by: Node, posture_damage: float) -> void:
	cancel_attack()
	resolve.damage_posture(posture_damage)


## True when the formula can be spoken over this creature.
func can_be_catalogued() -> bool:
	return (
		resolve.has_yielded() and GameSession.bestiary.state_of(data.id) < Bestiary.State.CATALOGUED
	)


## The formula is complete: the creature comes apart into lines of ink and
## runs onto its page. Returns false if it cannot be catalogued now.
func write_into_page() -> bool:
	if not can_be_catalogued():
		return false
	var passage_id: StringName = data.passage.id if data.passage != null else &""
	GameSession.bestiary.catalogue(data.id, passage_id)
	bt_player.set_active(false)
	remove_from_group(LockOn.GROUP)
	catalogued.emit()
	var tween := create_tween()
	tween.tween_property(visual, "scale", Vector3(0.05, 0.05, 0.05), 0.8)
	tween.tween_callback(queue_free)
	return true


## Called by the roar task: Wren hears it if close enough.
func on_roared() -> void:
	roared.emit()
	var foe := target()
	if roar_line != &"" and foe != null and distance_to(foe) <= hearing_range:
		GameSession.bestiary.add_line(data.id, roar_line)


## Current BT target, if any.
func target() -> Node3D:
	var bb := bt_player.blackboard
	return bb.get_var(&"target", null, false) if bb != null else null


func _step_attack(delta: float) -> void:
	var a := current_attack
	_attack_time += delta
	var foe := target()
	if _attack_time < extra_windup:
		# The slower first tell: hold the pose a little longer.
		stop()
		return
	var t := _attack_time - extra_windup
	strike_in = a.windup - t if t < a.windup else -1.0
	if t < a.windup:
		stop()
		if a.step_in > 0.0 and t < a.windup - STEP_IN_LEAD:
			_step_in = a.step_in
			if foe != null:
				_step_in = clampf(distance_to(foe) - a.reach * STEP_IN_ROOM, 0.0, a.step_in)
		if foe != null and t < a.windup * a.aim_cutoff:
			face(foe.global_position, delta, 2.0)
	elif t < a.windup + a.active:
		if not _hit_active:
			_hit_active = true
			_set_tell(true, false)
			hitbox.activate(a)
		_drive = facing() * a.travel_speed
	elif t < a.total_time():
		if _hit_active:
			_hit_active = false
			hitbox.deactivate()
		stop()
	else:
		_start_cooldown(a)
		_attack_time = -1.0
	if _step_in > 0.0:
		_throw_body(t - a.windup, delta)


## Moves the body into the blow, `second` seconds from the contact, and draws the hitbox back
## by as much.
func _throw_body(second: float, delta: float) -> void:
	if second < -STEP_IN_LEAD or _stepped >= _step_in:
		return
	var done := _step_in * smoothstep(-STEP_IN_LEAD, STEP_IN_FOLLOW, second + delta)
	_set_drive(facing() * (done - _stepped) / delta)
	hitbox_shape.position.z += done - _stepped
	_stepped = done
	if done >= _step_in:
		_drive = Vector3.ZERO


## Never shortens a longer cooldown: a broken part retires its attack for good.
func _start_cooldown(attack: AttackData) -> void:
	cooldowns[attack.id] = maxf(cooldowns.get(attack.id, 0.0), attack.cooldown)


## Cracked posture reads on the body (piano A2): head low, heavy breathing.
## A pitch on the whole visual, so it works with and without animation clips.
func _show_posture(delta: float) -> void:
	if has_tired_clips:
		return
	var cracked := resolve.is_cracked()
	_cracked_blend = move_toward(_cracked_blend, float(cracked), delta / CRACKED_EASE)
	if is_zero_approx(_cracked_blend):
		if _cracked_time > 0.0:
			_cracked_time = 0.0
			visual.rotation.x = 0.0
		return
	_cracked_time += delta
	var breath := sin(_cracked_time * TAU * CRACKED_BREATH_HZ)
	var weight := smoothstep(0.0, 1.0, _cracked_blend)
	visual.rotation.x = -deg_to_rad(CRACKED_PITCH + CRACKED_SWAY * breath) * weight


func _check_clues(delta: float) -> void:
	_clue_timer -= delta
	if _clue_timer > 0.0 or smell_line == &"":
		return
	_clue_timer = 0.25
	for node in get_tree().get_nodes_in_group(&"player"):
		if node is Node3D and distance_to(node) <= smell_radius:
			GameSession.bestiary.add_line(data.id, smell_line)


func _update_phase() -> void:
	var thresholds: Array[float] = [data.phase_two_threshold]
	if not data.phase_thresholds.is_empty():
		thresholds = data.phase_thresholds
	var new_phase := AttackSelector.phase_for(resolve.ratio(), thresholds)
	if new_phase != phase:
		phase = new_phase
		_speed_scale = data.phase_two_speed_scale if phase >= 2 else 1.0
		phase_changed.emit(phase)


func _on_posture_broken() -> void:
	cancel_attack()
	Events.creature_stunned.emit(data.id)
	if animated:
		return
	visual.rotation.z = deg_to_rad(18.0)
	await get_tree().create_timer(resolve.stun_time).timeout
	visual.rotation.z = 0.0


func _on_yielded() -> void:
	cancel_attack()
	if not animated:
		visual.position.y = -0.35
	Events.creature_yielded.emit(data.id)


## Losing the hunt (design section 4): when Wren fades, the creature
## recovers half the Resolve it lost and goes back to its ground. The very
## first defeat is gentler: the creature flees to its lair (I-92, I-33).
func _on_actor_died(actor: Node) -> void:
	if actor != target() or resolve.has_yielded():
		return
	cancel_attack()
	bt_player.blackboard.set_var(&"target", null)
	if flee_on_first_defeat and GameSession.onboarding.take_first_defeat():
		resolve.apply_offense(resolve.max_resolve)
		Events.creature_fled.emit(data.id)
		return
	resolve.apply_offense((resolve.max_resolve - resolve.resolve) * 0.5)


func _set_tell(parryable: bool, on: bool) -> void:
	if not on:
		_ink_telling = false
	if _tell_material == null:
		return
	var color := TELEGRAPH_PARRYABLE if parryable else TELEGRAPH_DODGE
	var overlay := _tell_material as ShaderMaterial
	if overlay != null:
		# Overlay on a 3D model: a glow along the body's outline.
		overlay.set_shader_parameter(&"tint", Color(color, TELL_OVERLAY_ALPHA if on else 0.0))
		return
	var mat := _tell_material as StandardMaterial3D
	mat.emission_enabled = on
	mat.emission = color
	mat.emission_energy_multiplier = 1.5


## True while the white or red tell shows (for tests and the HUD).
func is_telling() -> bool:
	if _ink_telling:
		return true
	if _tell_material == null:
		return false
	var overlay := _tell_material as ShaderMaterial
	if overlay != null:
		return (overlay.get_shader_parameter(&"tint") as Color).a > 0.0
	return (_tell_material as StandardMaterial3D).emission_enabled


func _find_tell_material() -> Material:
	var model := get_node_or_null("Visual/Model")
	if model != null:
		return _make_tell_overlay(model)
	var body := get_node_or_null("Visual/Body") as MeshInstance3D
	if body == null or body.mesh == null:
		return null
	# Unique copy so two creatures never share a glowing material.
	var mat := body.mesh.surface_get_material(0)
	if mat is StandardMaterial3D:
		var copy: StandardMaterial3D = mat.duplicate()
		body.material_override = copy
		return copy
	return null


## A sling stone breaks a long windup (piano del moveset, mossa 20).
func _on_damaged_interrupt(info: DamageInfo) -> void:
	if not info.interrupts_charge or not is_attacking() or current_attack == null:
		return
	if current_attack.windup >= interruptible_windup and _attack_time < current_attack.windup:
		cancel_attack()


## The body gives way under a blow and springs back, so a hit is seen on the
## creature and not only in the sparks. Sideways only: states own the height.
func _on_damaged_flinch(info: DamageInfo) -> void:
	if info.direction == Vector3.ZERO:
		return
	var reach := FLINCH_HEAVY if info.heavy else FLINCH_LIGHT
	var push := global_basis.inverse() * info.direction.normalized() * reach
	if _flinch != null:
		_flinch.kill()
	_flinch = create_tween()
	_flinch.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_flinch.tween_property(visual, "position:x", push.x, 0.05)
	_flinch.parallel().tween_property(visual, "position:z", push.z, 0.05)
	var back := _flinch.tween_property(visual, "position:x", 0.0, 0.2)
	back.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var back_z := _flinch.parallel().tween_property(visual, "position:z", 0.0, 0.2)
	back_z.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_clench(info.heavy)


## The body contracts under the blow and lets go again.
func _clench(heavy: bool) -> void:
	var model := visual.get_node_or_null("Model") as Node3D
	if model == null:
		return
	if _clench_tween != null:
		_clench_tween.kill()
	else:
		_rest_scale = model.scale
	var amount := CLENCH_HEAVY if heavy else CLENCH_LIGHT
	_clench_tween = create_tween()
	_clench_tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	var squeezed := _rest_scale * Vector3(1.0 + amount, 1.0 - amount, 1.0 - amount)
	_clench_tween.tween_property(model, "scale", squeezed, 0.05)
	var release := _clench_tween.tween_property(model, "scale", _rest_scale, 0.22)
	release.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## A bait landed: a hungry creature within smell range follows it for
## `seconds`, then forgets it (mossa 28).
func smell_bait(bait: Node3D, seconds: float) -> void:
	if bait_smell_range <= 0.0 or resolve.is_incapacitated() or resolve.has_yielded():
		return
	if global_position.distance_to(bait.global_position) > bait_smell_range:
		return
	cancel_attack()
	bt_player.blackboard.set_var(&"target", bait)
	await get_tree().create_timer(seconds).timeout
	if is_instance_valid(bait) and target() == bait:
		bt_player.blackboard.set_var(&"target", null)


## A 3D model's materials come from the art pipeline: the tell glows as a
## transparent overlay on every mesh of the model instead.
func _make_tell_overlay(model: Node) -> ShaderMaterial:
	var overlay := ShaderMaterial.new()
	overlay.shader = TELL_SHADER
	overlay.set_shader_parameter(&"tint", Color(TELEGRAPH_PARRYABLE, 0.0))
	for node in model.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).material_overlay = overlay
	return overlay


## An offering it accepts lowers its Resolve by the tool's share (a tale
## action). Subclasses may refuse it (a kappa already fighting).
func accept_offering(offering: QuickToolData) -> bool:
	resolve.apply_tale_action(resolve.max_resolve * offering.amount)
	return true
