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

@export_group("AI")
## Seconds before a creature may use this attack again.
@export var cooldown: float = 0.0
## First boss phase (1-based) in which the attack is used.
@export var min_phase: int = 1
## Fraction of the windup during which the creature still turns to aim.
## After it the attack is committed (design: "a moment of commitment").
@export_range(0.0, 1.0) var aim_cutoff: float = 0.6
## Forward speed during the active window (charges, lunges), m/s.
@export var travel_speed: float = 0.0


## Total duration of the attack from start to end of recovery.
func total_time() -> float:
	return windup + active + recovery
