## Data for one attack: numbers and timing, no animation.
##
## Timing is in seconds: windup (telegraph), active (hitbox on), recovery
## (vulnerable). Creature attacks use absolute numbers. In a weapon family's
## moveset `damage`, `poise_damage` and `reach` are multipliers of the
## weapon's stats; `Weapon.build_attack()` turns them into absolute values.
class_name AttackData
extends Resource

@export var id: StringName
@export var display_name: String
@export_group("Damage")
@export var damage: float = 10.0
@export var poise_damage: float = 10.0
@export var knockback: float = 2.0
@export var hit_type := CombatTypes.HitType.BLUNT
## White tell (true) can be parried; red-ink tell (false) must be dodged.
@export var parryable := true
@export_group("Timing")
@export var windup: float = 0.25
@export var active: float = 0.15
@export var recovery: float = 0.35
@export_group("Feel")
## Seconds the game freezes on contact.
@export var hitstop: float = 0.05
## Camera trauma added on contact (0..1).
@export var shake: float = 0.2
@export_group("Cost and reach")
@export var stamina_cost: float = 10.0
## Distance at which an AI considers this attack in range.
@export var reach: float = 2.0


## Total duration of the attack from start to end of recovery.
func total_time() -> float:
	return windup + active + recovery
