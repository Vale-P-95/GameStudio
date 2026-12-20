## A weapon family: the shared moveset (Pole, Blade, Sling...).
##
## Weapons are many, movesets are few (design section 3). The moves here
## hold multipliers; a Weapon turns them into absolute attacks.
class_name WeaponFamily
extends Resource

@export var id: StringName
@export var display_name: String
@export var ranged := false
## Light attack chain, in combo order.
@export var light_moves: Array[AttackData] = []
## Heavy attack (charged by holding in the full design).
@export var heavy_move: AttackData
## Base stamina per swing before the haft's weight.
@export var base_stamina_cost: float = 10.0
