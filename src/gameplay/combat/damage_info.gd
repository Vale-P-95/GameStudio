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
## Slash, pierce or blunt, compared with the target's skin.
var hit_type := CombatTypes.HitType.BLUNT
## False for red-ink attacks that cannot be blocked or parried.
var parryable := true
## Hit-stop duration in seconds requested by the attack.
var hitstop: float = 0.0
## World direction from attacker to target, flattened on the XZ plane.
var direction := Vector3.ZERO
## Where the blow met the body, set by the hurtbox.
var position := Vector3.ZERO
## Set by the receiver: the hit was blocked or parried.
var blocked := false
var parried := false
## True when the hit landed on a part still standing (I-50).
var weak_point := false
## Damage multiplier against any breakable part.
var part_bonus: float = 1.0
## Extra multiplier against the part the page marks (I-48 window).
var marked_bonus: float = 1.0
## Breaks a long creature windup (quick sling, mossa 20).
var interrupts_charge := false
## The hit came from a heavy blow.
var heavy := false
## The hit came from a thrown stone.
var ranged := false
## Special mechanic of the blow (AttackData.effect).
var effect: StringName
## Defence points ignored on a part still standing.
var defense_pierce := 0.0
## A low sweep that passes under a jump.
var jumpable := false


## Convenience constructor from an AttackData resource.
static func from_attack(attack: AttackData, from: Node, to: Node) -> DamageInfo:
	var info := DamageInfo.new()
	info.attacker = from
	info.target = to
	info.amount = attack.damage
	info.poise_damage = attack.poise_damage
	info.knockback = attack.knockback
	info.hitstop = attack.hitstop
	info.hit_type = attack.hit_type
	info.parryable = attack.parryable
	info.part_bonus = attack.part_bonus
	info.marked_bonus = attack.marked_bonus
	info.interrupts_charge = attack.interrupts_charge
	info.heavy = attack.heavy
	info.ranged = attack.ranged
	info.jumpable = attack.jumpable
	info.effect = attack.effect
	info.defense_pierce = attack.defense_pierce
	return info
