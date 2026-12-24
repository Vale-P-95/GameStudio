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
## Player moveset only: how fast the whole blow plays, clip included (1.2 is
## 20% quicker). The one value to retune a blow traced on a reference video.
@export_range(0.5, 2.0) var tempo := 1.0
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
## Attacks the creature likes to chain after this one, best first ("Poi" in the design).
@export var follow_ups: Array[StringName] = []
## First boss phase (1-based) in which the attack is used.
@export var min_phase: int = 1
## Last boss phase in which the attack is used (0: every phase from `min_phase`).
@export var max_phase: int = 0
## Fraction of the windup during which the creature still turns to aim.
## After it the attack is committed (design: "a moment of commitment").
@export_range(0.0, 1.0) var aim_cutoff: float = 0.6
## Forward speed during the active window (charges, lunges), m/s.
@export var travel_speed: float = 0.0
## Metres the body throws itself into the blow while it lands, when the target leaves room.
## Only the body: the reach of the blow stays where the tell put it.
@export var step_in: float = 0.0

@export_group("Player moveset")
## Animation state the attack plays (see PlayerAnimator.CLIPS).
@export var anim: StringName = &"attack"
## Light attacks can be cut short by a dodge once the hit is over (I-49).
@export var cancel_into_dodge := false
## Width of the hit box across Wren, metres.
@export var hit_width: float = 1.0
## The box is centred on Wren (spins) instead of reaching forward.
@export var hit_centered := false
## How many breakable parts of the same creature one swing can hurt. Above 1
## the extra parts lose their own strength; Resolve and posture drop once.
@export_range(1, 4) var parts_per_target: int = 1
## Extra seconds the button can be held at the end of the windup (0: no charge).
@export var charge_time: float = 0.0
## Charge levels reached evenly across `charge_time`.
@export var charge_levels: int = 0
## Damage and posture added per charge level, as a fraction of the base.
@export var charge_step: float = 0.0
## The active window lasts until Wren touches the ground (jump attacks).
@export var until_ground := false
## Downward speed while an air attack waits to land, m/s.
@export var dive_speed: float = 0.0
## Damage multiplier against breakable parts (the page strike breaks them).
@export var part_bonus: float = 1.0
## Large feedback, a brief tight camera and long hit-stop on contact.
@export var page_strike := false
## A heavy blow: tips the kappa's dish while it staggers.
@export var heavy := false
## A low sweep (piano B1): jumping over it avoids it; it shows a ground line.
@export var jumpable := false
## A hit that breaks a creature's long (charged) windup (the quick sling).
@export var interrupts_charge := false
## A thrown stone, not a swing: reaches parts only a shot can (breath sacs).
@export var ranged := false
## Special mechanic of the blow, resolved by WeaponEffects: "drop", "whirl",
## "hook", "stitch" or "pin". Empty: none.
@export var effect: StringName
## Defence points ignored when the blow lands on a part still standing.
@export var defense_pierce: float = 0.0
@export_group("Trail")
## Colour of the weapon trail drawn during the active window.
@export var trail_color := Color(0.12, 0.09, 0.06, 0.85)
## Seconds a trail point stays visible.
@export var trail_life: float = 0.15

## Total duration of the attack from start to end of recovery.
## Set at run time on a copy (never saved): extra damage against the part
## the page marks, for the perfect-dodge window (I-48).
var marked_bonus: float = 1.0


func total_time() -> float:
	return windup + active + recovery


## Charge level reached after holding for [param held] seconds (0 = none).
func charge_level(held: float) -> int:
	if charge_time <= 0.0 or charge_levels <= 0:
		return 0
	var per_level := charge_time / charge_levels
	return clampi(int(floor((held + 0.0001) / per_level)), 0, charge_levels)


## Copy of this attack with the damage of charge [param level].
func charged(level: int) -> AttackData:
	var copy: AttackData = duplicate()
	var bonus := 1.0 + charge_step * level
	copy.damage = damage * bonus
	copy.poise_damage = poise_damage * bonus
	copy.knockback = knockback * bonus
	copy.shake = minf(shake * bonus, 1.0)
	return copy
