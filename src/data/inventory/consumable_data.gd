## A consumable of the binder's kit (armi-oggetti-valuta.md, section 7).
## Generated from armi-oggetti.json by tools/balance/gen_inventory_resources.py.
class_name ConsumableData
extends ItemData

enum Refill { FREE_AT_REST, CRAFT, BUY }

## Kit limit without pouches, and with every pouch.
@export var kit_base: int = 1
@export var kit_max: int = 1
@export var refill := Refill.CRAFT
## Materials for one unit. Empty: it cannot be crafted.
@export var recipe: Dictionary[StringName, int] = {}
## Land where it first appears, 1-7.
@export_range(1, 7) var land: int = 1
