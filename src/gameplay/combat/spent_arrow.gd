## An arrow standing where it struck the ground, a wall or a tree. Wren takes
## it back by walking up to it, if there is room in the quiver.
class_name SpentArrow
extends Node3D

## Distance at which Wren picks it up, metres.
const REACH := 1.3
## Seconds before it is lost.
const LIFETIME := 90.0

var ammo: SlingAmmoData
var quiver: SlingPouch
var archer: Node3D
var _age := 0.0


## Leaves `shot`'s arrow standing with its point at `point`.
static func plant(shot: SlingStone, point: Vector3, parent: Node) -> SpentArrow:
	var arrow := SpentArrow.new()
	arrow.ammo = shot.ammo
	arrow.quiver = shot.quiver
	arrow.archer = shot.attacker as Node3D
	var model := shot.ammo.scene.instantiate() as Node3D
	# The point sinks a little into what it struck.
	model.position.z = shot.ammo.scene_length - 0.06
	arrow.add_child(model)
	parent.add_child(arrow)
	arrow.global_transform = Transform3D(SlingStone.facing_basis(shot.velocity), point)
	return arrow


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > LIFETIME:
		queue_free()
		return
	if archer == null or quiver == null or not is_instance_valid(archer):
		return
	if archer.global_position.distance_to(global_position) <= REACH and quiver.give_back(ammo):
		Sfx.play_at(get_parent(), global_position, "res://audio/wren/wren_arrow_pickup_%02d.wav")
		queue_free()
