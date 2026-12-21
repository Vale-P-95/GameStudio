## Something Wren wears on top of the body: a hat, a pouch, a scroll case.
##
## The model is attached to one bone of the body with an offset.
class_name Accessory
extends Resource

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var scene: PackedScene
## Bone of Wren's skeleton the model follows (DEF-* names).
@export var bone: StringName = &"DEF-spine.003"
## Placement relative to the bone.
@export var offset := Transform3D.IDENTITY
