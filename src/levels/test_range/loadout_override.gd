## Swaps Wren's melee weapons in a test scene, leaving the shared stats alone.
##
## The starting loadout of the vertical slice stays pole only (D-023): this
## node lets a test range try other weapons with the same player scene.
class_name LoadoutOverride
extends Node

@export var player: Player
@export var melee_weapons: Array[Weapon] = []


func _ready() -> void:
	apply()


## Gives `player` its own copy of the stats, carrying `melee_weapons`.
func apply() -> void:
	if player == null or melee_weapons.is_empty():
		return
	var stats: PlayerStats = player.stats.duplicate()
	stats.melee_weapons = melee_weapons
	player.stats = stats
	player.equip(0)
