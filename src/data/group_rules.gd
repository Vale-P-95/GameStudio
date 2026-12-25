## Numbers of the fights with more than one creature (design/mechanics/scontri-di-gruppo.md).
class_name GroupRules
extends Resource

const PATH := "res://src/resources/creatures/group_rules.tres"

## How many creatures may attack Wren together where no land says otherwise.
@export var attackers: int = 1
## The same, land by land (id of the layout file: "eight_vales").
@export var attackers_by_land: Dictionary[String, int] = {}
## Seconds between the end of an attack and the next creature's turn, when more than one
## waits: drawn between the two, so the blows never fall in a rhythm.
@export var breath_min: float = 0.3
@export var breath_max: float = 1.1
## A creature that took the turn and has not struck by now gives it back.
@export var patience: float = 5.0
## Extra tell of an attack that starts out of the screen, seconds.
@export var hidden_warning: float = 0.25
## Least seconds between two calls in the same fight: never a chorus.
@export var call_gap: float = 3.0

@export_group("Who goes next")
## Points for being on screen, for being close, for having just been struck, for each
## second of waiting; points lost for having had the last turn.
@export var seen_points: float = 1.2
@export var near_points: float = 0.8
@export var struck_points: float = 1.5
@export var wait_points: float = 0.12
@export var last_turn_points: float = 0.6
## Up to this many points by luck, drawn anew for every wait: without them equal creatures
## would strike in a fixed order.
@export var luck_points: float = 2.0


func limit_for(land: String) -> int:
	return maxi(attackers_by_land.get(land, attackers), 1)


## A creature's claim on the next attack.
func claim(
	seen: bool, distance: float, ring: float, struck: bool, waited: float, had_last_turn: bool
) -> float:
	var points := seen_points if seen else 0.0
	points += near_points * clampf(1.0 - distance / maxf(ring * 2.0, 0.1), 0.0, 1.0)
	points += struck_points if struck else 0.0
	points += wait_points * waited
	points -= last_turn_points if had_last_turn else 0.0
	return points
