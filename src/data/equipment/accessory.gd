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
## Cloth tuning, used only when the model is skinned to CLOTH-* chains (mantles):
## how fast a chain returns to its rest shape, how much of its motion it keeps,
## how hard it falls, and the radius each joint keeps from the arm colliders.
@export_range(0.0, 4.0) var cloth_stiffness := 1.6
@export_range(0.0, 1.0) var cloth_drag := 0.55
@export_range(0.0, 4.0) var cloth_gravity := 0.6
@export_range(0.0, 0.2) var cloth_radius := 0.03
