## Straw dummy for trying weapons (design: "fantoccio di paglia").
##
## Lock-on target with a Hurtbox and a ResolveComponent. When its Resolve
## reaches zero it waits `reset_delay` seconds and stands up again.
class_name TargetDummy
extends StaticBody3D

@export var lock_on_height: float = 1.2
@export var reset_delay: float = 2.0

@onready var resolve: ResolveComponent = $ResolveComponent
@onready var mesh: MeshInstance3D = $Mesh


func _ready() -> void:
	add_to_group(LockOn.GROUP)
	resolve.damaged.connect(_on_damaged)
	resolve.yielded.connect(_on_yielded)


## Point the camera and player face while locked on.
func get_lock_on_point() -> Vector3:
	return global_position + Vector3.UP * lock_on_height


func _on_damaged(_info: DamageInfo) -> void:
	var tween := create_tween()
	mesh.scale = Vector3(1.15, 0.85, 1.15)
	tween.tween_property(mesh, "scale", Vector3.ONE, 0.15)


func _on_yielded() -> void:
	mesh.rotation_degrees.x = 80.0
	await get_tree().create_timer(reset_delay).timeout
	mesh.rotation_degrees.x = 0.0
	resolve.reset()
