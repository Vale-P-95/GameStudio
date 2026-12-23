## Pure attack choice for creature AI.
class_name AttackSelector
extends RefCounted

## A follow-up is worth walking to when Wren is within this many times its reach.
const STEP_IN := 1.5
## Weight of an attack that hurts little (a howl, a cloud): it must still turn up.
const LEAST_WEIGHT := 6.0


## Picks an attack for the current `distance` and `phase`.
## `cooldowns` maps attack id to seconds left. Prefers the strongest attack
## already in reach; if none is in reach, returns the longest-reach attack
## available (the creature approaches or charges with it). Null if none.
static func choose(
	attacks: Array[AttackData], distance: float, phase: int, cooldowns: Dictionary
) -> AttackData:
	var in_reach: AttackData = null
	var longest: AttackData = null
	for attack in attacks:
		if not _usable(attack, phase, cooldowns):
			continue
		if distance <= attack.reach:
			if in_reach == null or attack.damage > in_reach.damage:
				in_reach = attack
		if longest == null or attack.reach > longest.reach:
			longest = attack
	return in_reach if in_reach != null else longest


## The attack after `last`: never the same twice while another one reaches, and most of
## the time (`follow_chance`) the one the design chains to it (`AttackData.follow_ups`).
## Otherwise a draw among those in reach, the stronger the likelier. `roll` and `draw`
## are two numbers 0..1. With nothing else to do it falls back on `choose`.
static func next(
	attacks: Array[AttackData],
	distance: float,
	phase: int,
	cooldowns: Dictionary,
	last: AttackData,
	follow_chance: float,
	roll: float,
	draw: float
) -> AttackData:
	var ready: Array[AttackData] = []
	for attack in attacks:
		if attack != last and _usable(attack, phase, cooldowns):
			ready.append(attack)
	if last != null and roll < follow_chance:
		for id in last.follow_ups:
			for attack in ready:
				if attack.id == id and distance <= attack.reach * STEP_IN:
					return attack
	var in_reach := ready.filter(func(a: AttackData) -> bool: return distance <= a.reach)
	if in_reach.is_empty():
		return choose(attacks, distance, phase, cooldowns)
	var total := 0.0
	for attack: AttackData in in_reach:
		total += maxf(attack.damage, LEAST_WEIGHT)
	var left := draw * total
	for attack: AttackData in in_reach:
		left -= maxf(attack.damage, LEAST_WEIGHT)
		if left < 0.0:
			return attack
	return in_reach.back()


## `next` for a creature in the world, with its own draws and memory.
static func next_for(
	creature: Creature, pool: Array[AttackData], distance: float, phase: int
) -> AttackData:
	var rng := creature.rng
	return next(
		pool,
		distance,
		phase,
		creature.cooldowns,
		creature.last_attack,
		creature.data.follow_chance,
		rng.randf(),
		rng.randf()
	)


static func _usable(attack: AttackData, phase: int, cooldowns: Dictionary) -> bool:
	if attack.min_phase > phase or (attack.max_phase > 0 and phase > attack.max_phase):
		return false
	return cooldowns.get(attack.id, 0.0) <= 0.0


## Phase (1-based) for a Resolve fraction, given descending thresholds.
static func phase_for(resolve_ratio: float, thresholds: Array[float]) -> int:
	var phase := 1
	for threshold in thresholds:
		if resolve_ratio <= threshold:
			phase += 1
	return phase
