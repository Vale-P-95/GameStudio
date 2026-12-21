## A look for Wren: the body's colours plus a set of accessories.
##
## The bound coat's grades and its water, fever and cold variants (design
## section 6) are outfits; so are cosmetic looks. Numbers live elsewhere.
class_name Outfit
extends Resource

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
## Replaces the body's base colour texture. Null keeps the default look.
@export var body_texture: Texture2D
@export var accessories: Array[Accessory] = []
## Whole dressed body (skinned glTF made from the Higgsfield concept and bound to
## Wren's bones). When set it replaces the body mesh; the Skin it carries holds
## its own bind pose, so Wren's animations drive it by bone name.
@export var body_scene: PackedScene
