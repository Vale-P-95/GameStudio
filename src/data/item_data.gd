## Placeholder item definition. Inventory is not in the vertical slice;
## this exists so the data layout is settled early.
class_name ItemData
extends Resource

enum Kind { KEY, CONSUMABLE, CURIO }

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var kind := Kind.CURIO
@export var icon: Texture2D
@export var max_stack: int = 1
