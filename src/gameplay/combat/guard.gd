## Pure rules for blocking and parrying.
class_name Guard
extends RefCounted

enum Result { NONE, BLOCK, PARRY }

## Half-angle in degrees of the cone in front of the defender that a guard covers.
const GUARD_HALF_ANGLE := 75.0


## Decides what a raised guard does against a hit.
## `guard_time` is how long the guard has been up (negative if not up).
## `facing` is the defender's flat forward; `hit_dir` points from attacker to defender.
## Red-ink attacks (`parryable` false) go through any guard.
static func resolve(
	guard_time: float, parry_window: float, facing: Vector3, hit_dir: Vector3, parryable := true
) -> Result:
	if guard_time < 0.0 or not parryable:
		return Result.NONE
	var to_attacker := Vector3(-hit_dir.x, 0.0, -hit_dir.z)
	var front := Vector3(facing.x, 0.0, facing.z)
	if to_attacker.length_squared() > 0.0001 and front.length_squared() > 0.0001:
		if rad_to_deg(front.angle_to(to_attacker)) > GUARD_HALF_ANGLE:
			return Result.NONE
	if guard_time <= parry_window:
		return Result.PARRY
	return Result.BLOCK


## Damage that goes through a block, given the binding's guard (0..1).
static func blocked_damage(amount: float, guard: float) -> float:
	return amount * (1.0 - clampf(guard, 0.0, 1.0))
