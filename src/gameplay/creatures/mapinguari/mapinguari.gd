## Mapinguari, the howl in the wet wood (design/mechanics/incontri-comuni.md section 6).
##
## First half: he crouches, then leaps on the spot where Wren stood when he stopped turning
## (`mp_ambush_leap`, red blot on the ground), or shuts his vertical mouth on her
## (`mp_vertical_bite`).
## Second half: he pulls his own mouth open and howls (`mp_howl`), and rips a fallen bough from the
## ground to sweep with it (`mp_palm_swing`). Only while he howls the navel is bare: a heavy blow
## there is the tale action of the row `navel`, and doubles him over.
class_name Mapinguari
extends Creature

## Emitted when a heavy blow finds the navel during the howl.
signal navel_struck
## Emitted when he comes down at the end of the leap.
signal landed(point: Vector3)

const LEAP := &"mp_ambush_leap"
const BITE := &"mp_vertical_bite"
const HOWL := &"mp_howl"
const SWING := &"mp_palm_swing"
const NAVEL_LINE := &"navel"
## Second at which the bough is in his fist, and seconds from the end of the sweep to letting go.
const GRAB_AT := 0.05
const LET_GO_AFTER := 0.3

@export_group("Leap")
## Metres before the prey where his feet come down: the fists reach the rest.
@export var leap_short: float = 1.7
## Metres across of the blot that shows where the fists land.
@export var leap_width: float = 3.6

@export_group("Howl and navel")
## Share of max Resolve a heavy blow to the navel takes away.
@export var navel_share: float = 0.25
## Seconds he stays doubled over.
@export var navel_stun: float = 3.5
## Seconds after the howl in which the navel is still bare.
@export var navel_grace: float = 0.35

@export_group("Blows")
## Width of the box that hurts, metres: for the fists and the mouth, and for the bough.
@export var blow_width: float = 2.6
@export var sweep_width: float = 6.0

## Height of the lock-on point: the middle of the mouth.
@export var lock_point_height: float = 2.3

var _landing := Vector3.INF
var _was_in_air := false
var _howled := false
var _club: MapinguariClub
var _mark: SasabonsamMark
var _ring: HowlRing
var _earth: EarthBurst

@onready var mouth: BreakablePart = $MouthPart
@onready var _mouth_box: Area3D = $MouthHurtbox
@onready var _navel_box: Area3D = $NavelHurtbox
@onready var _skeleton: Skeleton3D = visual.find_children("*", "Skeleton3D", true, false)[0]
@onready var _howl_voice: AudioStreamPlayer3D = $HowlVoice


func _ready() -> void:
	super._ready()
	_howl_voice.stream = Sfx.takes("res://audio/sfx/sfx_mapinguari_howl_%02d.wav", 1.04)
	hitbox_shape.shape = hitbox_shape.shape.duplicate()
	_mark = SasabonsamMark.new()
	_mark.width = leap_width
	add_child(_mark)
	_ring = HowlRing.new()
	add_child(_ring)
	_earth = EarthBurst.new()
	_earth.top_level = true
	add_child(_earth)
	var eye := MapinguariEye.new()
	eye.owner_creature = self
	_skeleton.add_child(eye)
	resolve.posture_broken.connect(_drop_everything)
	resolve.yielded.connect(_drop_everything)


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	_follow_body()
	_navel_box.monitorable = navel_open()


func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * lock_point_height


## True while the howl leaves the navel bare.
func navel_open() -> bool:
	if resolve.has_yielded() or not is_attacking() or current_attack.id != HOWL:
		return false
	var second := attack_second()
	var last := current_attack.windup + current_attack.active + navel_grace
	return second >= current_attack.windup - 0.1 and second <= last


## The tale action of the navel (row `navel`): a quarter of his Resolve, and he folds in two.
func strike_navel() -> void:
	if not navel_open():
		return
	GameSession.bestiary.add_line(data.id, NAVEL_LINE)
	resolve.apply_tale_action(resolve.max_resolve * navel_share)
	resolve.stun_for(navel_stun)
	navel_struck.emit()


## Second of the running attack on the timeline of its clip; negative when none runs.
func attack_second() -> float:
	return _attack_time - extra_windup if is_attacking() else -1.0


func start_attack(attack: AttackData) -> bool:
	if not super.start_attack(attack):
		return false
	_landing = Vector3.INF
	_was_in_air = false
	_howled = false
	var box := hitbox_shape.shape as BoxShape3D
	box.size.x = sweep_width if attack.id == SWING else blow_width
	if attack.id == LEAP:
		# The fists come down in front of him, not along the whole flight.
		box.size.z = leap_short + leap_width * 0.5
		hitbox_shape.position.z = -box.size.z * 0.5
	# The howl reaches all around him, and not through this box.
	hitbox_shape.disabled = attack.id == HOWL
	return true


func cancel_attack() -> void:
	super.cancel_attack()
	_landing = Vector3.INF
	if _mark != null:
		_mark.show_at(Vector3.ZERO, -1.0)


func _step_attack(delta: float) -> void:
	var attack := current_attack
	super._step_attack(delta)
	if not is_attacking():
		return
	match attack.id:
		LEAP:
			_step_leap(attack, delta)
		HOWL:
			_step_howl(attack)
		SWING:
			_step_swing(attack)


## He chooses the spot when he stops turning, and then flies there whatever Wren does.
func _step_leap(attack: AttackData, delta: float) -> void:
	var second := attack_second()
	var contact := attack.windup + attack.active
	if second < attack.windup * attack.aim_cutoff:
		return
	if _landing == Vector3.INF:
		var foe := target()
		var prey := foe.global_position if foe != null else global_position + facing() * 4.0
		_landing = landing_for(global_position, prey, leap_short, attack.reach)
	var blow := _landing + facing() * leap_short
	var start := attack.windup * attack.aim_cutoff
	_mark.show_at(blow, inverse_lerp(start, contact, second))
	if second < attack.windup:
		face(_landing + (_landing - global_position), delta)
		return
	if second < contact:
		_was_in_air = true
		var way := _landing - global_position
		way.y = 0.0
		way /= maxf(contact - second, delta)
		velocity.x = way.x
		velocity.z = way.z
	elif _was_in_air:
		_was_in_air = false
		var point := global_position + facing() * leap_short
		_earth.global_position = point
		_earth.throw_up()
		Events.feedback_requested.emit(attack.shake, 0.0)
		landed.emit(point)


## Where his feet touch down: on the way to the prey, `short` metres before it, never past `reach`.
static func landing_for(from: Vector3, prey: Vector3, short: float, reach: float) -> Vector3:
	var way := prey - from
	way.y = 0.0
	var far := clampf(way.length() - short, 0.0, reach - short)
	return from + way.normalized() * far


## One wave of air, all around: it hurts nobody but throws back who is near and breaks the guard.
func _step_howl(attack: AttackData) -> void:
	if _howled or attack_second() < attack.windup:
		return
	_howled = true
	_howl_voice.play()
	_ring.burst(attack.reach, attack.active)
	Events.feedback_requested.emit(attack.shake, 0.0)
	for node in get_tree().get_nodes_in_group(&"player"):
		var wren := node as Node3D
		if wren == null or distance_to(wren) > attack.reach:
			continue
		var hurtbox := wren.get_node_or_null("Hurtbox") as Hurtbox
		if hurtbox == null:
			continue
		var info := DamageInfo.from_attack(attack, self, wren)
		var away := wren.global_position - global_position
		away.y = 0.0
		info.direction = away.normalized() if away.length() > 0.1 else facing()
		hurtbox.receive_hit(info)


func _step_swing(attack: AttackData) -> void:
	var second := attack_second()
	var over := attack.windup + attack.active + LET_GO_AFTER
	if _club == null and second >= GRAB_AT and second < attack.windup:
		_club = MapinguariClub.new()
		_club.carrier = self
		_club.skeleton = _skeleton
		get_parent().add_child(_club)
	elif _club != null and second >= over:
		_club.let_go()
		_club = null


func _drop_everything() -> void:
	if _club != null:
		_club.let_go()
		_club = null


## The two soft spots ride on the bones that carry them.
func _follow_body() -> void:
	_mouth_box.global_position = _on_bone("chest", Vector3(0.0, 2.35, 0.62))
	_navel_box.global_position = _on_bone("belly", Vector3(0.0, 1.68, 0.82))


## A point given in the rest pose of the model, carried by `bone`.
func _on_bone(bone: String, rest_point: Vector3) -> Vector3:
	var index := _skeleton.find_bone(bone)
	var moved := _skeleton.get_bone_global_pose(index)
	var rest := _skeleton.get_bone_global_rest(index)
	return _skeleton.global_transform * (moved * rest.affine_inverse() * rest_point)
