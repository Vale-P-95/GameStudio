## Everything the game needs to know about one creature of the Bestiary.
##
## One `.tres` per creature in `src/resources/creatures/`. Text comes from
## design/narrative/vertical-slice-script.md ("Bestiary pages"); numbers are
## placeholders until design/mechanics/ defines them.
class_name CreatureData
extends Resource

enum Disposition { HOSTILE, NEUTRAL, BENEVOLENT }
enum Size { SMALL, MEDIUM, LARGE, HUGE }

@export var id: StringName
@export var display_name: String
@export var disposition := Disposition.HOSTILE
@export var size := Size.LARGE

@export_group("Page")
## The redacted text the creature walks out with ("As found").
@export_multiline var page_as_found: String
## Lines the player adds by studying. Order is display order.
@export var page_lines: Array[PageLineData] = []
@export var passage: PassageData

@export_group("Stats")
@export var max_health: float = 100.0
## Poise breaks into a stagger when it reaches zero.
@export var max_poise: float = 50.0
@export var poise_regen: float = 10.0
@export var walk_speed: float = 2.0
@export var run_speed: float = 5.5
@export var turn_speed: float = 6.0

@export_group("Senses")
@export var sight_range: float = 14.0
## Field of view in degrees, centred on the creature's forward axis.
@export var sight_angle: float = 120.0
## Beyond this distance an aggroed creature gives up and returns.
@export var leash_range: float = 30.0

@export_group("Combat")
@export var attacks: Array[AttackData] = []
## Health fraction below which the creature enters its second phase.
@export_range(0.0, 1.0) var phase_two_threshold: float = 0.5
## Speed multiplier in phase two.
@export var phase_two_speed_scale: float = 1.25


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
