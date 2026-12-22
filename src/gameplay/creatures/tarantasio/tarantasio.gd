## Tarantasio, the great clash (design/mechanics/incontri-e-bestiario.md, section 4):
## three phases that ask three questions. Phase 1 lunges from the reeds
## (parry), phase 2 breathes fever fog (leave it, smoke it, shoot the sacs),
## phase 3 throws itself at the shore, where the thin flats strand it.
## Each phase change waits for the end of the current action, then the
## dragon dives for a few seconds: a breather for the player.
class_name Tarantasio
extends Creature

## Emitted when the dragon runs aground on the thin flats (`tarantasio_stranded`).
signal stranded
## Emitted when it dives between phases, and when it surfaces again.
signal dive_changed(diving: bool)

## Depth of the hit box that leads a charge, metres.
const CHARGE_DEPTH := 4.0

## Seconds of the dive between phases.
@export var dive_time: float = 3.0
## Share of max Resolve lost when it runs aground.
@export var strand_share: float = 0.1
## Seconds the posture stays broken after running aground.
@export var strand_stun: float = 8.0
## Seconds before it can run aground again.
@export var strand_cooldown: float = 20.0
## Share of max Resolve lost for each breath sac broken.
@export var sac_share: float = 0.05
## Seconds without fever fog after a sac breaks.
@export var fog_break_time: float = 20.0
## Fever cloud: radius, lifetime and stamina drain per second.
@export var fog_radius: float = 10.0
@export var fog_lifetime: float = 20.0
@export var fog_drain: float = 8.0
## Metres from the body centre to the head, along the facing.
@export var head_distance: float = 7.5
@export var head_height: float = 3.5

## True while it dives between phases.
var diving := false
var _dive_left := 0.0
var _strand_left := 0.0
var _no_fog_left := 0.0
var _breath_pending := -1.0


func _ready() -> void:
	super._ready()
	phase_changed.connect(_on_phase_changed)
	attack_started.connect(_on_attack_started)
	for part_name in [&"SacLeftPart", &"SacRightPart"]:
		var sac := get_node_or_null(NodePath(part_name)) as BreakablePart
		if sac != null:
			sac.broken.connect(_on_sac_broken)
	var tail := get_node_or_null("TailPart") as BreakablePart
	if tail != null:
		tail.broken.connect(_on_tail_broken)


func _physics_process(delta: float) -> void:
	_strand_left = maxf(_strand_left - delta, 0.0)
	_no_fog_left = maxf(_no_fog_left - delta, 0.0)
	if _breath_pending >= 0.0:
		_breath_pending -= delta
		if _breath_pending < 0.0:
			_breathe_fog()
	if diving:
		_dive_left -= delta
		if _dive_left <= 0.0:
			_surface()
	super._physics_process(delta)


## The lock-on aims at the raised head.
func get_lock_on_point() -> Vector3:
	return global_position + facing() * head_distance + Vector3.UP * head_height


## Not on screen while it dives.
func is_targetable() -> bool:
	return not diving


## Width and placement of the hit box come from each move.
func start_attack(attack: AttackData) -> bool:
	if diving or not super.start_attack(attack):
		return false
	var box := hitbox_shape.shape as BoxShape3D
	if box != null:
		box.size.x = attack.hit_width
		if attack.hit_centered:
			box.size.z = attack.hit_width
			hitbox_shape.position.z = 0.0
		elif attack.travel_speed > 0.0:
			# A charge strikes with the head: from the centre it never got past the body.
			box.size.z = CHARGE_DEPTH
			hitbox_shape.position.z = -(head_distance + 1.0)
	return true


## Runs aground on the thin flats: a tale action, and a long stagger.
func strand() -> void:
	if _strand_left > 0.0 or diving or resolve.has_yielded():
		return
	_strand_left = strand_cooldown
	cancel_attack()
	resolve.apply_tale_action(resolve.max_resolve * strand_share)
	resolve.stun_for(strand_stun)
	stranded.emit()


## Seconds left before the fog can come back after a broken sac.
func fog_blocked_time() -> float:
	return _no_fog_left


func _on_phase_changed(_new_phase: int) -> void:
	if resolve.has_yielded():
		return
	diving = true
	_dive_left = dive_time
	resolve.immune = true
	bt_player.set_active(false)
	stop()
	visual.position.y = -2.5
	dive_changed.emit(true)


func _surface() -> void:
	diving = false
	resolve.immune = false
	visual.position.y = 0.0
	bt_player.set_active(true)
	dive_changed.emit(false)
	# It comes back up roaring: the new phase is heard as well as seen.
	roared.emit()


func _on_attack_started(attack: AttackData) -> void:
	if attack.id == &"t_fever_breath":
		_breath_pending = attack.windup


func _breathe_fog() -> void:
	if current_attack == null or current_attack.id != &"t_fever_breath" or not is_attacking():
		return
	if _no_fog_left > 0.0:
		return
	var cloud := FeverCloud.create(fog_radius, fog_lifetime, fog_drain)
	get_parent().add_child(cloud)
	cloud.global_position = global_position + facing() * (head_distance + fog_radius * 0.5)


func _on_sac_broken() -> void:
	resolve.apply_tale_action(resolve.max_resolve * sac_share)
	FeverCloud.clear_all(get_tree())
	_no_fog_left = fog_break_time


func _on_tail_broken() -> void:
	cooldowns[&"t_tail_sweep"] = INF
