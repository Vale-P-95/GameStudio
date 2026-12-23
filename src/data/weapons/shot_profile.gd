## How a ranged weapon is drawn and how its shots fly (sling, bow).
##
## A family without one shoots like the sling, whose numbers are in PlayerStats.
class_name ShotProfile
extends Resource

## The button held longer than this aims; a shorter tap shoots at once.
@export var tap_time: float = 0.2
## Seconds of aiming to reach a full-power shot.
@export var charge_time: float = 1.2
## Seconds between two aimed shots.
@export var reload_time: float = 0.5
## Walk speed multiplier while aiming.
@export var aim_walk: float = 0.4
## Speed of an uncharged shot, metres per second.
@export var speed: float = 36.0
## Full-power shot: speed and damage multipliers.
@export var charged_speed: float = 1.6
@export var charged_damage: float = 2.0
## Pull of gravity on the shot, as a part of the world's.
@export var gravity_scale: float = 0.3
## Seconds a shot flies before it is lost.
@export var lifetime: float = 2.0


## The sling's profile, from the player's stats.
static func from_sling(stats: PlayerStats) -> ShotProfile:
	var profile := ShotProfile.new()
	profile.tap_time = stats.sling_tap_time
	profile.charge_time = stats.sling_charge_time
	profile.reload_time = stats.sling_reload_time
	profile.aim_walk = stats.sling_aim_walk
	profile.speed = stats.sling_projectile_speed
	profile.charged_speed = stats.sling_charged_speed
	profile.charged_damage = stats.sling_charged_damage
	return profile


## Speed of a shot let go at `charge` (0 to 1).
func speed_at(charge: float) -> float:
	return speed * lerpf(1.0, charged_speed, charge)
