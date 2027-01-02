## Tunable numbers for Wren. Health is called Ink in the UI. One instance:
## `src/resources/player/player_stats.tres`.
class_name PlayerStats
extends Resource

@export_group("Movement")
## Normal pace (a brisk jog). The name stays for saved .tres files.
@export var walk_speed: float = 4.5
## Slow walk, toggled with the walk key (C).
@export var stroll_speed: float = 1.8
@export var sprint_speed: float = 6.0
## Pace while keeping low (crouch key), m/s.
@export var crouch_speed: float = 0.84
## Body height while keeping low; 0 for a body that has no such move.
@export var crouch_height: float = 0.0
@export var acceleration: float = 30.0
@export var air_control: float = 0.35
@export var turn_speed: float = 12.0
@export var jump_velocity: float = 5.0
## Extra gravity when falling, so jumps feel less floaty.
@export var fall_gravity_scale: float = 1.6
## Reversing the stick past this angle while sprinting plants a foot and turns.
@export var skid_angle_degrees: float = 135.0
@export var skid_min_speed: float = 5.5
@export var skid_time: float = 0.28
## How far the brake pose is pushed past the clip (1 = as animated).
@export var skid_emphasis: float = 1.35
## Body lean into turns, visual only.
@export var lean_max_degrees: float = 12.0
## Downward speed (m/s) from which a landing counts as heavy (squash, dust).
@export var heavy_landing_speed: float = 6.0
@export var coyote_time: float = 0.12
@export var jump_buffer: float = 0.12

@export_group("Dodge")
## The dodge takes two shapes (piano del moveset, mosse 25-26): a short side
## step while locked on, a long roll otherwise. `dodge_*` is the step.
@export var dodge_distance: float = 2.5
## Way of a dodge with the stick at rest: -1 backwards, 1 forwards.
@export var still_dodge: float = -1.0
@export var dodge_time: float = 0.25
## Invulnerability window, measured from the start of the dodge.
@export var dodge_iframes: float = 0.2
@export var dodge_cooldown: float = 0.15
## Roll without lock-on (mossa 26).
@export var roll_distance: float = 4.0
@export var roll_time: float = 0.55
@export var roll_iframes: float = 0.25
@export var roll_cost: float = 20.0

@export_group("Stamina")
@export var max_stamina: float = 100.0
@export var stamina_regen: float = 30.0
## Seconds after spending before regeneration starts.
@export var stamina_regen_delay: float = 0.8
## Stamina per second while sprinting in combat.
@export var sprint_cost_per_second: float = 15.0
## Out of combat (no creature has spotted Wren) sprinting is free (I-47).
@export var sprint_free_out_of_combat: bool = true
@export var dodge_cost: float = 15.0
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
## After this long on the ground, jump skips the rest of the wait.
@export var respawn_skip_after: float = 0.8
@export var defense: float = 5.0

@export_group("Flow")
@export var max_flow: float = 100.0
@export var flow_on_parry: float = 25.0
@export var flow_on_close_dodge: float = 15.0
@export var flow_on_hit: float = 4.0
## A dodge that starts this close before a hit lands is a close dodge.
@export var close_dodge_window: float = 0.15
## A close dodge is a perfect dodge (mossa 27, I-48): for this long, hits on
## the part the page marks deal `perfect_part_bonus` times their damage.
## A second perfect dodge restarts the window, it never stacks.
@export var perfect_window: float = 1.0
@export var perfect_part_bonus: float = 1.5
## A light pressed this long after a parry or perfect dodge is the
## counter (mossa 24).
@export var counter_window: float = 0.5
## A light this close to a stunned creature is the page strike (mossa 19).
@export var page_strike_range: float = 2.8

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
## Seconds an attack or dodge pressed while busy waits for Wren to be free.
@export var input_buffer: float = 0.2
## Last part of a light attack's recovery that moving the stick cuts short.
@export_range(0.0, 1.0) var move_cancel_fraction: float = 0.34
## Seconds on guard after the last blow, with no enemy near; then she stands at ease.
@export_range(0.0, 30.0) var sword_guard_time: float = 4.0
## Seconds at ease with the sword in hand before it goes back to its sheath.
@export_range(0.0, 60.0) var sword_sheathe_time: float = 3.0
## Forward push during an attack's windup, metres per second.
@export var attack_lunge: float = 2.5
@export var sling_projectile_speed: float = 28.0
## Sling held longer than this aims (mossa 21); a shorter tap throws at
## once (mossa 20).
@export var sling_tap_time: float = 0.2
## Seconds of aiming to reach a full-power shot.
@export var sling_charge_time: float = 1.0
## Full-power shot: speed and damage multipliers.
@export var sling_charged_speed: float = 1.5
@export var sling_charged_damage: float = 1.6
## Seconds between two aimed shots.
@export var sling_reload_time: float = 0.4
## Walk speed multiplier while aiming.
@export var sling_aim_walk: float = 0.45
## Kinds of sling ammunition, in the order the key steps through them.
@export var sling_ammo: Array[SlingAmmoData] = []
## A light pressed this long after a dodge ends becomes the sweep (mossa 18).
@export var dodge_attack_window: float = 0.25

@export_group("Quick tools")
## The four belt slots (piano del moveset, mosse 28-31; I-51).
@export var quick_tools: Array[QuickToolData] = []
## Seconds Wren holds the bow gesture.
@export var bow_time: float = 2.0
## How far the bow is pushed past the clip (1 = as animated), upper body only.
@export var bow_emphasis: float = 1.35

@export_group("Lock-on")
@export var lock_on_range: float = 18.0
@export var lock_on_break_range: float = 24.0

@export_group("Traversal")
## Piano del moveset, mosse 5-10. Heights are measured from Wren's feet.
## Lowest obstacle top that triggers a vault (lower ones are stepped over).
@export var vault_min_height: float = 0.35
## Highest obstacle top that is vaulted while running (mossa 6).
@export var vault_max_height: float = 1.2
## Deepest obstacle that is vaulted; deeper ones are climbed onto as ledges.
@export var vault_max_depth: float = 1.0
## Minimum ground speed for an automatic vault, m/s.
@export var vault_min_speed: float = 3.0
## How far ahead a vault is seen on the run: she needs the last steps for the take-off (m).
@export var vault_reach: float = 1.1
## How far ahead the sensors look for obstacles, metres.
@export var traversal_reach: float = 0.7
## Highest step (stair, sill, deck) Wren walks up without jumping, metres.
@export var step_height: float = 0.35
## A step counts only when its top goes on at least this far (posts and rails do not).
@export var step_depth: float = 0.4
## Speed at which the body catches up after a step, metres per second.
@export var step_smoothing: float = 2.5
## Speed up and down a ladder, metres per second.
@export var ladder_speed: float = 1.8
## Highest ledge Wren grabs with the jump button (mossa 7).
@export var ledge_max_height: float = 2.2
## Seconds of the step off the top of a ladder.
@export var ledge_time: float = 0.6
## How fast the pull-up onto an edge runs: 1 as it was made (2.3 s hanging, less from a low edge).
@export var ledge_rate: float = 1.0
## Slide from a sprint with the dodge button (mossa 8).
@export var slide_time: float = 0.7
## Body height while sliding: passes under 1 m of clearance.
@export var slide_height: float = 0.9
## Ground speed at the end of a slide, m/s.
@export var slide_end_speed: float = 2.5
## Falls higher than this roll on landing when moving, or lock Wren (mossa 5).
@export var roll_fall_height: float = 3.0
## Seconds of lock after a high fall without a roll.
@export var hard_landing_time: float = 0.3
## Above this fall height every metre costs health.
@export var fall_damage_height: float = 6.0
@export var fall_damage_per_metre: float = 10.0
## A dodge press this long before touching down turns into a landing roll.
@export var landing_roll_buffer: float = 0.3
## Climbing on marked surfaces (mossa 10, I-47 and I-52).
@export var climb_speed: float = 0.75
## Seconds of climbing that cost nothing: short climbs are free.
@export var climb_free_time: float = 5.0
## Grip, in seconds, spent on long climbs after the free time; refills on rest holds.
@export var climb_grip: float = 10.0
@export var climb_grip_regen: float = 4.0
## Push away from the wall when jumping off it, m/s (back and up).
@export var climb_jump_back: float = 4.0
@export var climb_jump_up: float = 4.0
