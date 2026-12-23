## Ḫumbaba, the guardian of Cedar Deep, the way of force: seven fires
## (design/mechanics/incontri-cedar-deep.md section 6 and
## design/mechanics/boss-non-letali.md section 3). First playable draft.
##
## Each fire asks one question and uses only its own moves (`fire_moves`).
## A fire ends only at the end of an action: Ḫumbaba kneels and breathes for
## `breather_time` seconds, without attacking and without losing Resolve.
## After the stomp he stays down for `kneel_time` with the neck open: a heavy
## blow to the neck is a tale action. The splendour of the current fire can
## be broken only while he recovers or kneels. He never leaves the ring of
## great cedars; if Wren waits outside too long he takes back half of what
## the current fire lost. If Wren fades, the current fire is lit full again
## and the spent ones stay spent.
class_name Humbaba
extends Creature

## Emitted when he goes down on one knee (breather, after the stomp) and up again.
signal pose_held(held: bool)
## Emitted when a fire goes out and the breather starts (1..6), for HUD and audio.
signal fire_spent(fire: int)
## Emitted when the splendour of the current fire breaks.
signal splendour_broken(fire: int)

const FIST_SWEEP := &"h_fist_sweep"
const BACKHAND := &"h_backhand"
const STOMP := &"h_stomp"
const FLOOD_VOICE := &"h_flood_voice"
const FIRE_WORD := &"h_fire_word"
const DEATH_BREATH := &"h_death_breath"
const ROOT_GRASP := &"h_root_grasp"
const SPLENDOUR_COLOR := Color(1.0, 0.76, 0.38)
## Lamps around his body, their distance from his middle and their height for the lowest and
## the highest ring (m).
const LAMPS := 3
const LAMP_RADIUS := 3.2
const LAMP_LOW := 1.6
const LAMP_HIGH := 5.5

@export_group("Fires")
## Moves of each fire, in order (fire 1 first). Ids of `data.attacks`.
@export var fire_moves: Array[PackedStringArray] = []
## Seconds of the breather between two fires.
@export var breather_time: float = 20.0

@export_group("Ring of cedars")
## Radius in metres of the ring around `home`; he does not chase past it.
@export var ring_radius: float = 45.0
## Seconds Wren can stay outside before he recovers.
@export var ring_wait: float = 20.0
## Share of the Resolve lost in the current fire he recovers then.
@export var ring_refund: float = 0.5

@export_group("Stomp and neck")
## Seconds he stays down after the stomp, neck open.
@export var kneel_time: float = 1.5
## Share of max Resolve a heavy blow to the neck removes.
@export var neck_share: float = 0.04
## Seconds the posture stays broken after the neck blow.
@export var neck_stun: float = 2.0
@export var stomp_radius: float = 4.0
## Height of the lock-on point, chest of the giant.
@export var lock_point_height: float = 3.5

@export_group("Splendours")
## Share of max Resolve lost when the splendour of the fire breaks.
@export var splendour_share: float = 0.03
## Glow of the ring of the current fire, the one that can be broken.
@export var burning_glow: float = 3.5
## Glow of the rings that wait their turn.
@export var resting_glow: float = 1.0
## Light that the burning splendour throws on his body and on the ground, and its reach (m).
@export var splendour_light: float = 1.6
@export var splendour_reach: float = 9.0

@export_group("Area moves")
@export var grasp_radius: float = 2.5
@export var voice_reach: float = 16.0
@export var voice_angle: float = 60.0
@export var fire_length: float = 24.0
@export var fire_width: float = 2.5
## Seconds the roots stay alight after the word of fire.
@export var fire_burn: float = 6.0
@export var breath_radius: float = 6.0
## Metres in front of him where the cloud starts.
@export var breath_distance: float = 8.0
## Seconds between two hits of a lasting danger (burning root, cloud).
@export var rehit_interval: float = 1.0
## Wind that carries the death breath, metres per second.
@export var wind_speed: float = 1.5
## Seconds between two turns of the wind (a quarter turn each).
@export var wind_turn_time: float = 20.0

## True while he kneels and breathes between two fires.
var breathing := false
## True while he is down after the stomp, neck open.
var kneeling := false
## Direction the wind blows, flat.
var wind := Vector3.RIGHT

var _pose_left := 0.0
var _outside_time := 0.0
var _refunded := false
var _wind_left := 0.0
var _last_red := false

var _lamps: Array[OmniLight3D] = []

@onready var splendour: BreakablePart = get_node_or_null("SplendourPart")
@onready var _splendour_box: Area3D = get_node_or_null("Visual/SplendourHurtbox")
@onready var _neck_box: Area3D = get_node_or_null("Visual/NeckHurtbox")


func _ready() -> void:
	super._ready()
	_wind_left = wind_turn_time
	phase_changed.connect(_on_phase_changed)
	attack_started.connect(_on_attack_started)
	if splendour != null:
		splendour.broken.connect(_on_splendour_broken)
	_light_splendour()
	_show_splendour()


func _physics_process(delta: float) -> void:
	_wind_left -= delta
	if _wind_left <= 0.0:
		_wind_left = wind_turn_time
		wind = wind.rotated(Vector3.UP, PI * 0.5)
	if _pose_left > 0.0:
		_pose_left -= delta
		if _pose_left <= 0.0:
			_stand_up()
	_watch_ring(delta)
	# Weak points take hits only while open, so a closed one never eats a swing.
	if _splendour_box != null:
		_splendour_box.monitorable = is_exposed() and not splendour.is_broken()
	if _neck_box != null:
		_neck_box.monitorable = neck_open()
	var was_attacking := is_attacking()
	var ended: AttackData = current_attack
	super._physics_process(delta)
	if was_attacking and not is_attacking() and ended != null and ended.id == STOMP:
		_kneel(kneel_time, false)


func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * lock_point_height


## Not seen past the ring of great cedars.
func can_see(node: Node3D) -> bool:
	return in_ring(node.global_position) and super.can_see(node)


## True if `point` is inside the ring of great cedars.
func in_ring(point: Vector3) -> bool:
	var flat := point - home
	flat.y = 0.0
	return flat.length() <= ring_radius


## Ids of the moves of the current fire.
func moves_now() -> PackedStringArray:
	if fire_moves.is_empty():
		return PackedStringArray()
	return fire_moves[clampi(phase - 1, 0, fire_moves.size() - 1)]


## Picks the move for `distance`: only the current fire's moves, and in the
## last fire never two red (dodge) moves in a row. Null if none is ready.
func pick_attack(distance: float) -> AttackData:
	if breathing or kneeling:
		return null
	var pool: Array[AttackData] = []
	var last_fire := phase >= fire_moves.size()
	for id in moves_now():
		var attack := data.get_attack(StringName(id))
		if attack == null:
			continue
		if last_fire and _last_red and not attack.parryable:
			continue
		pool.append(attack)
	return AttackSelector.choose(pool, distance, 1, cooldowns)


## Resolve fraction at which the current fire started.
func fire_top() -> float:
	if phase <= 1 or data.phase_thresholds.is_empty():
		return 1.0
	return data.phase_thresholds[mini(phase - 2, data.phase_thresholds.size() - 1)]


## True while the splendour and the neck can be struck: recovery or kneeling.
func is_exposed() -> bool:
	if kneeling or breathing:
		return kneeling
	if not is_attacking() or current_attack == null:
		return false
	return _attack_time - extra_windup >= current_attack.windup + current_attack.active


## True while a heavy blow to the neck counts (down after the stomp).
func neck_open() -> bool:
	return kneeling and not resolve.has_yielded()


## The tale action of the neck (row `king_and_companion`).
func strike_neck() -> void:
	if not neck_open():
		return
	resolve.apply_tale_action(resolve.max_resolve * neck_share)
	resolve.stun_for(neck_stun)


func start_attack(attack: AttackData) -> bool:
	if breathing or kneeling or not super.start_attack(attack):
		return false
	_last_red = not attack.parryable
	# Area moves hurt through their ground danger, not the body hitbox.
	hitbox_shape.disabled = _hazard_shape(attack.id) >= 0
	return true


func _on_attack_started(attack: AttackData) -> void:
	var shape := _hazard_shape(attack.id)
	if shape < 0:
		return
	var foe := target()
	var forward := facing()
	if foe != null:
		# Cone, burning root and cloud open toward Wren, not where he faced.
		forward = foe.global_position - global_position
		forward.y = 0.0
		if forward.length() < 0.1:
			forward = facing()
		forward = forward.normalized()
	var where := global_position
	var hazard_size := stomp_radius
	match attack.id:
		ROOT_GRASP:
			hazard_size = grasp_radius
			if foe != null:
				where = foe.global_position
		FLOOD_VOICE:
			hazard_size = voice_reach
		FIRE_WORD:
			hazard_size = fire_length
		DEATH_BREATH:
			hazard_size = breath_radius
			where = global_position + forward * breath_distance
	where.y = global_position.y
	var hazard := HumbabaHazard.create(shape, attack, self, where, forward)
	hazard.size = hazard_size
	hazard.width = fire_width
	hazard.cone_angle = voice_angle
	hazard.warn_time = attack.windup
	hazard.live_time = attack.active
	match attack.id:
		FIRE_WORD:
			hazard.live_time = fire_burn
			hazard.rehit_interval = rehit_interval
		DEATH_BREATH:
			hazard.rehit_interval = rehit_interval
			hazard.drift = wind * wind_speed
	get_parent().add_child(hazard)


func _hazard_shape(id: StringName) -> int:
	match id:
		STOMP, ROOT_GRASP, DEATH_BREATH:
			return HumbabaHazard.Shape.DISC
		FLOOD_VOICE:
			return HumbabaHazard.Shape.CONE
		FIRE_WORD:
			return HumbabaHazard.Shape.STRIP
	return -1


func _on_phase_changed(new_phase: int) -> void:
	if resolve.has_yielded():
		return
	fire_spent.emit(new_phase - 1)
	_show_splendour()
	_kneel(breather_time, true)


func _kneel(seconds: float, breather: bool) -> void:
	breathing = breather
	kneeling = not breather
	_pose_left = seconds
	resolve.immune = breather
	bt_player.set_active(false)
	stop()
	pose_held.emit(true)


func _stand_up() -> void:
	var was_breathing := breathing
	breathing = false
	kneeling = false
	resolve.immune = false
	if resolve.has_yielded():
		return
	bt_player.set_active(true)
	pose_held.emit(false)
	if was_breathing:
		roared.emit()


func _watch_ring(delta: float) -> void:
	for node in get_tree().get_nodes_in_group(&"player"):
		var player := node as Node3D
		if player == null:
			continue
		if in_ring(player.global_position):
			_outside_time = 0.0
			_refunded = false
			continue
		if target() == player:
			bt_player.blackboard.set_var(&"target", null)
		_outside_time += delta
		if _outside_time >= ring_wait and not _refunded and not resolve.has_yielded():
			_refunded = true
			var lost := fire_top() * resolve.max_resolve - resolve.resolve
			resolve.apply_offense(maxf(lost, 0.0) * ring_refund)


## Ring of light of a fire, inside the model. The fires go out from the ground
## up: the first one burns in the lowest ring, the closest to Wren.
func _splendour_ring(fire: int) -> MeshInstance3D:
	return visual.find_child("Splendor_%d" % (8 - fire), true, false) as MeshInstance3D


## Lamps outside the rings: the splendours are his only light under the crowns, and without
## it his dark skin is a hole in the wood. No shadows, so they cost little.
func _light_splendour() -> void:
	for i in LAMPS:
		var lamp := OmniLight3D.new()
		lamp.name = "SplendourLamp%d" % (i + 1)
		lamp.light_color = SPLENDOUR_COLOR
		lamp.omni_range = splendour_reach
		lamp.omni_attenuation = 1.2
		lamp.light_specular = 0.3
		lamp.shadow_enabled = false
		var turn := TAU * (i + 0.5) / LAMPS
		lamp.position = Vector3(sin(turn) * LAMP_RADIUS, 0.0, -cos(turn) * LAMP_RADIUS)
		visual.add_child(lamp)
		_lamps.append(lamp)


func _show_splendour() -> void:
	for lamp in _lamps:
		lamp.position.y = lerpf(LAMP_LOW, LAMP_HIGH, (clampi(phase, 1, 7) - 1) / 6.0)
		lamp.light_energy = splendour_light
		lamp.visible = phase <= 7
	var holder := visual.get_node_or_null("Splendours")
	if holder == null:
		return
	for fire in range(1, holder.get_child_count() + 1):
		var ring := _splendour_ring(fire)
		if ring == null:
			continue
		ring.visible = fire >= phase
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var glow := ring.get_active_material(0).duplicate() as BaseMaterial3D
		glow.emission_energy_multiplier = burning_glow if fire == phase else resting_glow
		ring.set_surface_override_material(0, glow)
	if splendour != null:
		splendour.hp = splendour.max_hp
		splendour.hide_on_break.clear()
		var current := holder.get_child(clampi(phase - 1, 0, holder.get_child_count() - 1))
		var burning := _splendour_ring(phase)
		if burning != null:
			splendour.hide_on_break.append(burning)
		if _splendour_box != null:
			_splendour_box.position = (current as Node3D).position


func _on_splendour_broken() -> void:
	resolve.apply_tale_action(resolve.max_resolve * splendour_share)
	splendour_broken.emit(phase)


## Losing the hunt (outcome `fled`): the current fire is lit full again,
## the spent ones stay spent.
func _on_actor_died(actor: Node) -> void:
	if actor != target() or resolve.has_yielded():
		return
	cancel_attack()
	bt_player.blackboard.set_var(&"target", null)
	var lost := fire_top() * resolve.max_resolve - resolve.resolve
	resolve.apply_offense(maxf(lost, 0.0))
