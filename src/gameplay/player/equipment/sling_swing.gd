## Makes the held sling bend and trail behind the hand while it whirls.
##
## The model (build_sling_hand.py) has a chain SLING-1..4 from the grip to the
## pouch. This node adds one SpringBoneSimulator3D to its skeleton. The stone is
## the mesh "Stone", so it can be hidden once it is thrown.
class_name SlingSwing
extends Node3D

const FIRST_BONE := "SLING-1"
const LAST_BONE := "SLING-4"

## Pull back to the straight, taut sling.
@export_range(0.0, 10.0, 0.05) var stiffness: float = 1.4
## How fast the swing dies out.
@export_range(0.0, 1.0, 0.01) var drag: float = 0.3
## Weight of the loaded pouch.
@export_range(0.0, 10.0, 0.05) var weight: float = 0.6
## Length of the last bone (m), from the end of the cords to the pouch's tip.
@export_range(0.02, 0.5, 0.01) var pouch_length: float = 0.15

var simulator: SpringBoneSimulator3D


func _ready() -> void:
	var skeletons := find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty() or (skeletons[0] as Skeleton3D).find_bone(FIRST_BONE) < 0:
		return
	simulator = SpringBoneSimulator3D.new()
	simulator.name = "SlingSprings"
	simulator.setting_count = 1
	simulator.set_root_bone_name(0, FIRST_BONE)
	simulator.set_end_bone_name(0, LAST_BONE)
	simulator.set_extend_end_bone(0, true)
	simulator.set_end_bone_length(0, pouch_length)
	simulator.set_stiffness(0, stiffness)
	simulator.set_drag(0, drag)
	simulator.set_gravity(0, weight)
	skeletons[0].add_child(simulator)


## The stone in the pouch, or null.
func stone() -> Node3D:
	return find_child("Stone", true, false) as Node3D
