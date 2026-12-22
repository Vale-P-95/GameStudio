## Swaps Wren's melee weapons or quick tools in a test scene, leaving the shared stats alone.
##
## The starting loadout of the vertical slice stays pole only (D-023): this
## node lets a test range try other gear with the same player scene.
class_name LoadoutOverride
extends Node

@export var player: Player
@export var melee_weapons: Array[Weapon] = []
@export var quick_tools: Array[QuickToolData] = []


func _ready() -> void:
	apply()


## Gives `player` its own copy of the stats, carrying the gear set here.
## An empty list keeps the usual one.
func apply() -> void:
	if player == null:
		return
	var stats: PlayerStats = player.stats.duplicate()
	if not melee_weapons.is_empty():
		stats.melee_weapons = melee_weapons
	if not quick_tools.is_empty():
		stats.quick_tools = quick_tools
		player.belt.equip(quick_tools)
	player.stats = stats
	player.equip(0)
