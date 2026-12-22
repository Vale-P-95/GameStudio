## A material of the world, used by recipes (armi-oggetti-valuta.md, section 6).
## Never a part of a creature (D-020). Generated from armi-oggetti.json by
## tools/balance/gen_inventory_resources.py.
class_name MaterialData
extends ItemData

enum How { GATHER, BUY }

## Land where it is first found, 1-7.
@export_range(1, 7) var land: int = 1
@export var how := How.GATHER
