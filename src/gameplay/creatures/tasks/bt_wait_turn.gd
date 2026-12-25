## Waits for its turn to attack without standing in line (I-137).
##
## Alone, it succeeds at once and changes nothing. While another creature holds the attack
## it keeps the fight alive in its own way (GroupTemper): walks round Wren, goes for her
## back, cuts in close and off again, calls, or watches. It always walks the way it looks,
## so the feet stay planted, and it goes round the side where nobody else stands.
@tool
extends BTAction

enum Act { CIRCLE, FLANK, PROBE, MENACE, WATCH }

## Radians the goal runs ahead of the body on the ring.
const LEAD := 0.7
## Metres off the ring from which it runs instead of walking.
const HURRY := 2.5
## Closer than this share of `near`, Wren pushes it into moving off.
const CROWDED := 0.75
## Two waiting creatures keep at least this angle between them, radians.
const ELBOW := 0.75
## Degrees off Wren's back at which the flank is reached.
const BEHIND := 25.0
## Degrees off the target at which a call is aimed at it.
const FACING := 25.0
## Seconds of trying to walk after which a body that got nowhere turns back.
const STUCK_TIME := 0.8
const STUCK_STEP := 0.25
## A share of the leash it never waits beyond.
const LEASH_SHARE := 0.85

@export var target_var: StringName = &"target"

var _act := Act.WATCH
var _last_act := Act.WATCH
var _left := 0.0
var _side := 1.0
var _called := false
var _waited := 0.0
var _luck := 0.0
var _resolve_before := 0.0
var _struck_left := 0.0
var _stuck_clock := 0.0
var _stuck_from := Vector3.ZERO


func _generate_name() -> String:
	return "WaitTurn"


func _enter() -> void:
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	if foe != null and foe.has_meta(AttackTurns.META):
		# Still holding a turn here means the last one led nowhere.
		(foe.get_meta(AttackTurns.META) as AttackTurns).give_back(creature)
	_waited = 0.0
	_luck = creature.rng.randf()
	_left = 0.0
	_struck_left = 0.0
	_resolve_before = creature.resolve.resolve


func _tick(delta: float) -> Status:
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	if not _fight_goes_on(creature, foe):
		creature.stop()
		return FAILURE
	var turns := AttackTurns.around(foe, creature)
	_notice_blows(creature, delta)
	var temper := creature.data.group_temper
	if temper == null:
		temper = GroupTemper.new()
	var claim := turns.rules.claim(
		CombatView.sees(creature.get_lock_on_point(), creature),
		creature.distance_to(foe),
		temper.ring,
		_struck_left > 0.0,
		_waited,
		turns.had_last_turn(creature)
	)
	if turns.ask(creature, claim + temper.boldness + _luck * turns.rules.luck_points):
		return SUCCESS
	_waited += delta
	_left -= delta
	var pressed := _crowded(creature, foe, temper) or ElbowRoom.push(creature) != Vector3.ZERO
	if _left <= 0.0 or (_standing() and pressed):
		_choose(creature, foe, temper, turns)
	_do(creature, foe, temper, delta)
	return RUNNING


func _fight_goes_on(creature: Creature, foe: Node3D) -> bool:
	if foe == null or not is_instance_valid(foe):
		return false
	if foe.has_method("is_targetable_by_creatures") and not foe.is_targetable_by_creatures():
		return false
	return creature.global_position.distance_to(creature.home) <= creature.data.leash_range


## A blow taken while it waits is answered soon: its claim goes up.
func _notice_blows(creature: Creature, delta: float) -> void:
	_struck_left = maxf(_struck_left - delta, 0.0)
	if creature.resolve.resolve < _resolve_before:
		_struck_left = 3.0
	_resolve_before = creature.resolve.resolve


func _choose(creature: Creature, foe: Node3D, temper: GroupTemper, turns: AttackTurns) -> void:
	var rng := creature.rng
	_last_act = _act
	_side = _free_side(creature, foe)
	_stuck_clock = 0.0
	_stuck_from = creature.global_position
	_called = false
	if _crowded(creature, foe, temper) or ElbowRoom.push(creature) != Vector3.ZERO:
		_begin(Act.CIRCLE, rng.randf_range(1.2, 2.0))
		return
	if creature.distance_to(foe) > temper.ring + HURRY:
		_begin(Act.CIRCLE, rng.randf_range(1.0, 1.8))
		return
	var weights := {
		Act.CIRCLE: temper.circle,
		Act.FLANK: 0.0 if _behind(creature, foe) else temper.flank,
		Act.PROBE: temper.probe,
		Act.MENACE: temper.menace,
		Act.WATCH: temper.watch,
	}
	if _last_act != Act.CIRCLE:
		weights[_last_act] = 0.0
	var act := _draw(weights, rng.randf())
	if act == Act.MENACE and not turns.may_call():
		act = Act.CIRCLE
	match act:
		Act.CIRCLE:
			_begin(act, rng.randf_range(1.6, 3.4))
		Act.FLANK:
			_side = _way_to_the_back(creature, foe)
			_begin(act, 4.0)
		Act.PROBE:
			_begin(act, rng.randf_range(1.8, 2.6))
		Act.MENACE:
			_begin(act, temper.menace_time + 0.6)
		_:
			_begin(act, rng.randf_range(0.7, 1.6))


func _begin(act: Act, seconds: float) -> void:
	_act = act
	_left = seconds


static func _draw(weights: Dictionary, roll: float) -> Act:
	var total := 0.0
	for act: Act in weights:
		total += weights[act]
	var left := roll * total
	for act: Act in weights:
		left -= weights[act]
		if left < 0.0:
			return act
	return Act.CIRCLE


func _standing() -> bool:
	return _act == Act.MENACE or _act == Act.WATCH


func _do(creature: Creature, foe: Node3D, temper: GroupTemper, delta: float) -> void:
	match _act:
		Act.CIRCLE:
			_go_round(creature, foe, temper.ring, creature.data.walk_speed, delta)
		Act.FLANK:
			if _behind(creature, foe):
				_begin(Act.WATCH, creature.rng.randf_range(0.8, 1.8))
			_go_round(creature, foe, temper.ring, creature.data.walk_speed, delta)
		Act.PROBE:
			# In on the first half, out on the second, always moving.
			var radius := temper.near if _left > 0.9 else temper.ring
			_go_round(creature, foe, radius, creature.data.run_speed, delta)
		Act.MENACE:
			_call(creature, foe, temper, delta)
		_:
			creature.stop()
			creature.face(foe.global_position, delta)


func _call(creature: Creature, foe: Node3D, temper: GroupTemper, delta: float) -> void:
	creature.stop()
	creature.face(foe.global_position, delta)
	if _called:
		return
	var to := foe.global_position - creature.global_position
	to.y = 0.0
	if rad_to_deg(creature.facing().angle_to(to.normalized())) > FACING:
		return
	_called = true
	_left = temper.menace_time
	creature.roar_started.emit(temper.menace_time)
	creature.roared.emit()


## Walks the ring round `foe` at `radius`, joining it on the way.
func _go_round(creature: Creature, foe: Node3D, radius: float, speed: float, delta: float) -> void:
	_turn_back_when_stuck(creature, delta)
	var gap := absf(creature.distance_to(foe) - radius)
	if gap > HURRY:
		speed = creature.data.run_speed
	var goal := ring_point(foe.global_position, creature.global_position, radius, _side)
	if goal.distance_to(creature.home) > creature.data.leash_range * LEASH_SHARE:
		_side = -_side
		goal = ring_point(foe.global_position, creature.global_position, radius, _side)
	var apart := ElbowRoom.push(creature)
	if apart != Vector3.ZERO:
		# Another body in the way: off to its free side, still round Wren.
		var way := (goal - creature.global_position).normalized() * 0.5 + apart
		goal = creature.global_position + way.normalized() * LEAD * radius
		speed = creature.data.run_speed
	creature.move_toward_point(goal, speed, delta)


func _turn_back_when_stuck(creature: Creature, delta: float) -> void:
	_stuck_clock += delta
	if _stuck_clock < STUCK_TIME:
		return
	if creature.global_position.distance_to(_stuck_from) < STUCK_STEP:
		_side = -_side
	_stuck_clock = 0.0
	_stuck_from = creature.global_position


## The point of the ring round `centre` a little ahead of `at`, going the way of `side`.
static func ring_point(centre: Vector3, at: Vector3, radius: float, side: float) -> Vector3:
	var from := at - centre
	var angle := atan2(from.x, from.z) + LEAD * side
	return Vector3(centre.x + sin(angle) * radius, at.y, centre.z + cos(angle) * radius)


static func angle_round(centre: Vector3, at: Vector3) -> float:
	return atan2(at.x - centre.x, at.z - centre.z)


func _crowded(creature: Creature, foe: Node3D, temper: GroupTemper) -> bool:
	return creature.distance_to(foe) < temper.near * CROWDED


## The way round with more room before the next creature that fights the same target.
func _free_side(creature: Creature, foe: Node3D) -> float:
	var mine := angle_round(foe.global_position, creature.global_position)
	var room := {1.0: TAU, -1.0: TAU}
	for node in creature.get_tree().get_nodes_in_group(LockOn.GROUP):
		var other := node as Creature
		if other == null or other == creature or other.target() != foe:
			continue
		var theirs := angle_round(foe.global_position, other.global_position)
		var ahead := fposmod(theirs - mine, TAU)
		room[1.0] = minf(room[1.0], ahead)
		room[-1.0] = minf(room[-1.0], TAU - ahead)
	if absf(room[1.0] - room[-1.0]) < ELBOW:
		return 1.0 if creature.rng.randf() < 0.5 else -1.0
	return 1.0 if room[1.0] > room[-1.0] else -1.0


func _behind(creature: Creature, foe: Node3D) -> bool:
	return absf(_angle_to_the_back(creature, foe)) < deg_to_rad(BEHIND)


func _way_to_the_back(creature: Creature, foe: Node3D) -> float:
	return 1.0 if _angle_to_the_back(creature, foe) > 0.0 else -1.0


func _angle_to_the_back(creature: Creature, foe: Node3D) -> float:
	if not foe.has_method(&"facing"):
		return 0.0
	var looks: Vector3 = foe.call(&"facing")
	var back := atan2(-looks.x, -looks.z)
	return angle_difference(angle_round(foe.global_position, creature.global_position), back)
