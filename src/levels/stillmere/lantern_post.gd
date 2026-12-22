## A lantern hung from a mooring post, to mark a place people gather at.
class_name LanternPost
extends Node3D

## Where the flame hangs, metres from the foot of the post.
const FLAME := Vector3(0.0, 2.12, 0.55)


func _ready() -> void:
	add_child(StillmereLevels.single("marsh_lamp_post"))
	var light := OmniLight3D.new()
	light.name = "Light"
	light.position = FLAME
	light.light_color = Color(1.0, 0.68, 0.36)
	light.light_energy = 2.4
	light.omni_range = 8.0
	add_child(light)
