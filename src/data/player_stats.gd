## Tunable numbers for Wren. Health is called Ink in the UI. One instance:
## `src/resources/player/player_stats.tres`.
class_name PlayerStats
extends Resource

@export_group("Movement")
@export var walk_speed: float = 4.5
@export var sprint_speed: float = 7.5
@export var acceleration: float = 30.0
@export var air_control: float = 0.35
@export var turn_speed: float = 12.0
@export var jump_velocity: float = 5.0
## Extra gravity when falling, so jumps feel less floaty.
@export var fall_gravity_scale: float = 1.6
## Reversing the stick past this angle while sprinting plants a foot and turns.
@export var skid_angle_degrees: float = 135.0
@export var skid_min_speed: float = 5.5
@export var skid_time: float = 0.2
## Body lean into turns, visual only.
@export var lean_max_degrees: float = 12.0
## Downward speed (m/s) from which a landing counts as heavy (squash, dust).
@export var heavy_landing_speed: float = 6.0
@export var coyote_time: float = 0.12
@export var jump_buffer: float = 0.12

@export_group("Dodge")
@export var dodge_speed: float = 11.0
@export var dodge_time: float = 0.35
## Invulnerability window, measured from the start of the dodge.
@export var dodge_iframes: float = 0.25
@export var dodge_cooldown: float = 0.15

@export_group("Stamina")
@export var max_stamina: float = 100.0
@export var stamina_regen: float = 30.0
## Seconds after spending before regeneration starts.
@export var stamina_regen_delay: float = 0.8
## Stamina per second while sprinting in combat.
@export var sprint_cost_per_second: float = 15.0
## Out of combat (no creature has spotted Wren) sprinting is free (I-47).
@export var sprint_free_out_of_combat: bool = true
@export var dodge_cost: float = 20.0
@export var jump_cost: float = 5.0

@export_group("Health and guard")
@export var max_health: float = 100.0
@export var block_stamina_per_damage: float = 1.0
## Seconds after raising the guard in which a hit counts as a parry.
@export var parry_window: float = 0.2
@export var hurt_iframes: float = 0.4
## Seconds of hit reaction after an unblocked hit or a guard break.
@export var hurt_time: float = 0.4
@export var respawn_delay: float = 3.0
@export var defense: float = 5.0

@export_group("Flow")
@export var max_flow: float = 100.0
@export var flow_on_parry: float = 25.0
@export var flow_on_close_dodge: float = 15.0
@export var flow_on_hit: float = 4.0
## A dodge that starts this close before a hit lands is a close dodge.
@export var close_dodge_window: float = 0.15

@export_group("Formula")
## Seconds the catalogue button is held to speak the formula.
@export var formula_time: float = 2.0
## Wren must stand this close to a yielded creature to speak the formula.
@export var formula_range: float = 3.0

@export_group("Attacks")
## Weapons carried at start: two melee and one ranged (design section 3).
@export var melee_weapons: Array[Weapon] = []
@export var ranged_weapon: Weapon
## Seconds after an attack during which the next input chains a combo.
@export var combo_window: float = 0.35
## Forward push during an attack's windup, metres per second.
@export var attack_lunge: float = 2.5
@export var sling_projectile_speed: float = 28.0

@export_group("Lock-on")
@export var lock_on_range: float = 18.0
@export var lock_on_break_range: float = 24.0
