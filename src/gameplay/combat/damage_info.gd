## One hit, as passed from a Hitbox to a Hurtbox and on to the Events bus.
class_name DamageInfo
extends RefCounted

## Node that owns the attack (player or creature root).
var attacker: Node
## Node that owns the hurtbox that was hit.
var target: Node
## Health removed before guard and modifiers.
var amount: float = 0.0
## Poise (stagger meter) removed.
var poise_damage: float = 0.0
## Horizontal push, metres per second, away from the attacker.
var knockback: float = 0.0
## Hit-stop duration in seconds requested by the attack.
var hitstop: float = 0.0
## World direction from attacker to target, flattened on the XZ plane.
var direction := Vector3.ZERO
## Set by the receiver: the hit was blocked or parried.
var blocked := false
var parried := false


## Convenience constructor from an AttackData resource.
static func from_attack(attack: AttackData, from: Node, to: Node) -> DamageInfo:
	var info := DamageInfo.new()
	info.attacker = from
	info.target = to
	info.amount = attack.damage
	info.poise_damage = attack.poise_damage
	info.knockback = attack.knockback
	info.hitstop = attack.hitstop
	return info
