## Pure attack choice for creature AI.
class_name AttackSelector
extends RefCounted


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
		if attack.min_phase > phase or (attack.max_phase > 0 and phase > attack.max_phase):
			continue
		if cooldowns.get(attack.id, 0.0) > 0.0:
			continue
		if distance <= attack.reach:
			if in_reach == null or attack.damage > in_reach.damage:
				in_reach = attack
		if longest == null or attack.reach > longest.reach:
			longest = attack
	return in_reach if in_reach != null else longest


## Phase (1-based) for a Resolve fraction, given descending thresholds.
static func phase_for(resolve_ratio: float, thresholds: Array[float]) -> int:
	var phase := 1
	for threshold in thresholds:
		if resolve_ratio <= threshold:
			phase += 1
	return phase
