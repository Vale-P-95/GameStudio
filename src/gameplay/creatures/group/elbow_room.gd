## Keeps the bodies of a group apart: creatures do not collide with each other.
class_name ElbowRoom
extends RefCounted

## Metres left free between the sides of two bodies.
const GAP := 1.2


## Away from the bodies closer than an elbow, zero when there is room.
static func push(creature: Creature) -> Vector3:
	var away := Vector3.ZERO
	for node in creature.get_tree().get_nodes_in_group(LockOn.GROUP):
		var other := node as Creature
		if other == null or other == creature:
			continue
		var room := body_radius(creature) + body_radius(other) + GAP
		var apart := creature.global_position - other.global_position
		apart.y = 0.0
		if apart.length() < room and apart.length() > 0.01:
			away += apart.normalized() * (1.0 - apart.length() / room)
	return away


## Half the solid body, seen from above: a long one counts its whole front.
static func body_radius(creature: Creature) -> float:
	var node := creature.get_node_or_null(^"CollisionShape3D") as CollisionShape3D
	var shape := node.shape if node != null else null
	if shape is BoxShape3D:
		return maxf((shape as BoxShape3D).size.x, (shape as BoxShape3D).size.z) * 0.5
	if shape is CapsuleShape3D:
		return (shape as CapsuleShape3D).radius
	return 0.5
