## The special mechanic of each weapon family on the creature it hits
## (design/mechanics/armi-oggetti-valuta.md, section 4). The numbers that
## are plain multipliers (posture of the maul, parts of the flail and of the
## twin tools) live in the move resources.
class_name WeaponEffects
extends RefCounted

## Drop: a large creature under this share of posture is knocked down.
const DROP_POSTURE := 0.3
## Whirl: seconds a charging creature is stopped.
const WHIRL_STOP := 0.8
## Stitch: seconds the posture does not come back.
const STITCH_STALL := 2.0
## Pin: seconds the struck part is nailed to the ground.
const PIN_HOLD := 3.0
## Hook: a small creature lands this far in front of Wren, after this long.
const HOOK_GAP := 1.4
const HOOK_PULL := 0.25
## Reel: seconds a fleeing creature is dragged down, and the speed, in m/s
## away from Wren, that counts as fleeing.
const REEL_HOLD := 2.5
const FLEE_SPEED := 0.5


## The posture of what `damageable` belongs to, or null for Wren and props.
static func victim_of(damageable: Node) -> ResolveComponent:
	if damageable is BreakablePart:
		return (damageable as BreakablePart).resolve
	return damageable as ResolveComponent


static func before_hit(info: DamageInfo, victim: ResolveComponent) -> void:
	if info.effect != &"drop":
		return
	var creature := victim.get_parent() as Creature
	if creature == null or creature.data == null or creature.data.size < CreatureData.Size.LARGE:
		return
	if victim.poise <= victim.max_poise * DROP_POSTURE:
		var scale: float = maxf(GameSession.accessibility.posture_scale, 0.01)
		info.poise_damage = maxf(info.poise_damage, victim.poise / scale + 1.0)


static func after_hit(info: DamageInfo, victim: ResolveComponent) -> void:
	if victim.has_yielded():
		return
	match info.effect:
		&"stitch":
			victim.stall_posture(STITCH_STALL)
		&"pin":
			if info.weak_point:
				_hold(victim, PIN_HOLD)
		&"whirl":
			var creature := victim.get_parent() as Creature
			if creature != null and creature.current_attack != null:
				if creature.current_attack.travel_speed > 0.0:
					_hold(victim, WHIRL_STOP)
		&"hook":
			_hook(info, victim)


static func _hold(victim: ResolveComponent, seconds: float) -> void:
	var creature := victim.get_parent() as Creature
	if creature != null:
		creature.cancel_attack()
	victim.hold_for(seconds)


## Pulls a small creature to Wren; a larger one that is running away is dragged
## down where it is.
static func _hook(info: DamageInfo, victim: ResolveComponent) -> void:
	var creature := victim.get_parent() as Creature
	var wren := info.attacker as Node3D
	if creature == null or creature.data == null or wren == null:
		return
	var away := creature.global_position - wren.global_position
	away.y = 0.0
	if creature.data.size == CreatureData.Size.SMALL and away.length() > HOOK_GAP:
		_hold(victim, HOOK_PULL * 2.0)
		var motion := -away.normalized() * (away.length() - HOOK_GAP)
		var from := creature.global_position
		var pull := creature.create_tween()
		pull.tween_method(
			func(at: float) -> void:
				creature.move_and_collide(from + motion * at - creature.global_position),
			0.0,
			1.0,
			HOOK_PULL
		)
	elif creature.velocity.dot(away.normalized()) > FLEE_SPEED:
		_hold(victim, REEL_HOLD)
