## Who may attack Wren now, when more than one creature fights her (I-137).
##
## One per target, kept on the target itself. A creature asks with `ask` on every tick it
## waits; the strongest claim gets the turn. Nobody has to give a turn back: every question
## first looks at who holds one, and drops whoever finished, was broken, yielded, lost sight
## of the target or left. A creature alone always gets its turn at once.
class_name AttackTurns
extends RefCounted

const META := &"attack_turns"
## A claim not repeated for this long is gone, seconds.
const CLAIM_LIFE := 0.25

var rules: GroupRules
var limit := 1
## Seconds of the running fight, moved on by whoever asks.
var now := 0.0
## Creature id -> {"creature", "at", "struck"}: the turns taken.
var _turns: Dictionary[int, Dictionary] = {}
## Creature id -> {"claim", "at"}.
var _claims: Dictionary[int, Dictionary] = {}
var _next_turn_at := 0.0
var _next_call_at := 0.0
var _last_taker := 0
var _target: Node3D
var _rng := RandomNumberGenerator.new()


func _init(target: Node3D, group_rules: GroupRules, attackers: int) -> void:
	_target = target
	rules = group_rules
	limit = attackers


## The turns around `target`, made when `asker` is the first to fight it.
static func around(target: Node3D, asker: Node) -> AttackTurns:
	if target.has_meta(META):
		return target.get_meta(META)
	var group_rules: GroupRules = load(GroupRules.PATH)
	var turns := AttackTurns.new(target, group_rules, group_rules.limit_for(land_of(asker)))
	target.set_meta(META, turns)
	return turns


## Id of the land `node` stands in, empty outside the lands.
static func land_of(node: Node) -> String:
	var above := node
	while above != null:
		if &"layout_path" in above:
			return WeaponFindsData.land_id(above.get(&"layout_path"))
		above = above.get_parent()
	return ""


## True when `creature` may attack now. `claim` says how much it should be the next.
func ask(creature: Creature, claim: float) -> bool:
	now = float(Engine.get_physics_frames()) / Engine.physics_ticks_per_second
	_look_at_the_turns()
	var id := creature.get_instance_id()
	if _turns.has(id):
		return true
	_claims[id] = {"claim": claim, "at": now}
	var alone := true
	for other: int in _claims.keys():
		if now - float(_claims[other]["at"]) > CLAIM_LIFE:
			_claims.erase(other)
		elif other != id:
			alone = false
			if float(_claims[other]["claim"]) > claim:
				return false
	if _turns.size() + _attacking_unasked(creature) >= limit:
		return false
	if now < _next_turn_at and not (alone and _last_taker == id):
		return false
	_turns[id] = {"creature": weakref(creature), "at": now, "struck": false}
	_claims.erase(id)
	_last_taker = id
	return true


## Gives the turn back before its time: the creature could not reach.
func give_back(creature: Creature) -> void:
	if _turns.erase(creature.get_instance_id()):
		_breathe()


## True from the first sign of an attack to the last moment it can hurt. While the body
## recovers, the next one may already come in: the pressure stays on, the blows do not pile up.
static func threatens(creature: Creature) -> bool:
	return creature.is_attacking() and (creature.strike_in >= 0.0 or creature.hitbox.is_active())


func has_turn(creature: Creature) -> bool:
	return _turns.has(creature.get_instance_id())


func had_last_turn(creature: Creature) -> bool:
	return _last_taker == creature.get_instance_id()


## True, and the voice is taken, when nobody called a moment ago.
func may_call() -> bool:
	if now < _next_call_at:
		return false
	_next_call_at = now + rules.call_gap
	return true


func _look_at_the_turns() -> void:
	for id: int in _turns.keys():
		var turn: Dictionary = _turns[id]
		var creature: Creature = (turn["creature"] as WeakRef).get_ref()
		if creature == null or not _still_in(creature):
			_turns.erase(id)
			_breathe()
		elif threatens(creature):
			turn["struck"] = true
		elif turn["struck"] or now - float(turn["at"]) > rules.patience:
			_turns.erase(id)
			_breathe()


func _still_in(creature: Creature) -> bool:
	return (
		creature.is_inside_tree()
		and not creature.is_queued_for_deletion()
		and not creature.resolve.is_incapacitated()
		and not creature.resolve.has_yielded()
		and creature.target() == _target
	)


## Attacks that never asked: a boss that leaps on its own still counts.
func _attacking_unasked(asker: Creature) -> int:
	var count := 0
	for node in asker.get_tree().get_nodes_in_group(LockOn.GROUP):
		var other := node as Creature
		if other == null or other == asker or _turns.has(other.get_instance_id()):
			continue
		if threatens(other) and other.target() == _target:
			count += 1
	return count


func _breathe() -> void:
	_next_turn_at = now + _rng.randf_range(rules.breath_min, rules.breath_max)
