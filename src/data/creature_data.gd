## Everything the game needs to know about one creature of the Bestiary.
##
## One `.tres` per creature in `src/resources/creatures/`. Text comes from
## design/narrative/vertical-slice-script.md ("Bestiary pages"). Creatures
## never die: combat lowers Resolve, and at zero the formula can be spoken
## (design/mechanics/meccaniche-di-gioco.md, sections 3-4). Numbers are
## provisional until the balance sheet.
class_name CreatureData
extends Resource

enum Disposition { HOSTILE, NEUTRAL, BENEVOLENT }
enum Size { SMALL, MEDIUM, LARGE, HUGE }
## What a blow throws off the body.
enum Surface { FLESH, FUR, SCALES, SHELL, BARK }

## Soft flesh that swings and muscles that swell (LivingBody). Tuned body by body.
@export var living_flesh := false
## How far the soft parts follow their swing, how much the muscles swell, and how many
## swings a second: the heavier the body, the slower and the fuller.
@export_range(0.0, 2.0) var living_give := 1.2
@export_range(0.0, 1.0) var living_muscle := 0.18
@export_range(0.5, 5.0) var living_frequency := 1.9
@export var id: StringName
@export var display_name: String
@export var disposition := Disposition.HOSTILE
@export var size := Size.LARGE
@export var surface := Surface.FLESH

@export_group("Page")
## The redacted text the creature walks out with ("As found").
@export_multiline var page_as_found: String
## Lines the player adds by studying. Order is display order.
@export var page_lines: Array[PageLineData] = []
@export var passage: PassageData

@export_group("Resolve and posture")
## Will to resist. Hits lower it a little, tale actions a lot, offences raise it.
@export var max_resolve: float = 100.0
## Hidden posture meter. At zero the creature is stunned.
@export var max_poise: float = 50.0
@export var poise_regen: float = 10.0
## Seconds a posture break keeps the creature down (design: 3-4 s).
@export var stun_time: float = 3.5
## Damage multiplier while stunned (design: every hit counts double).
@export var stun_damage_scale: float = 2.0
@export var skin := CombatTypes.SkinType.TOUGH
@export var defense: float = 10.0

@export_group("Movement")
@export var walk_speed: float = 2.0
@export var run_speed: float = 5.5
@export var turn_speed: float = 6.0

@export_group("Lock-on camera")
## Camera distance while this creature is locked on; 0 keeps the normal view.
@export var lock_camera_length: float = 0.0
## Metres the camera pivot rises with it.
@export var lock_camera_rise: float = 0.0
## Camera pitch while locked on it; only read with a lock_camera_length.
@export var lock_camera_pitch_degrees: float = -18.0

@export_group("Senses")
@export var sight_range: float = 14.0
## Field of view in degrees, centred on the creature's forward axis.
@export var sight_angle: float = 120.0
## Beyond this distance an aggroed creature gives up and returns.
@export var leash_range: float = 30.0

@export_group("Combat")
@export var attacks: Array[AttackData] = []
## How often it chains the attack the design puts after the last one
## (`AttackData.follow_ups`) instead of drawing among those in reach.
@export_range(0.0, 1.0) var follow_chance: float = 0.65
## Resolve fraction below which the creature enters its second phase.
@export_range(0.0, 1.0) var phase_two_threshold: float = 0.5
## Speed multiplier in phase two.
@export var phase_two_speed_scale: float = 1.25
## Descending Resolve fractions for bosses with more than two phases
## (Tarantasio: 0.66, 0.33). When set, it replaces `phase_two_threshold`.
@export var phase_thresholds: Array[float] = []
## What it does in a fight with others while it waits for its turn to attack.
@export var group_temper: GroupTemper


## Returns the line with `line_id`, or null.
func get_line(line_id: StringName) -> PageLineData:
	for line in page_lines:
		if line.id == line_id:
			return line
	return null


## Returns the attack with `attack_id`, or null.
func get_attack(attack_id: StringName) -> AttackData:
	for attack in attacks:
		if attack.id == attack_id:
			return attack
	return null
