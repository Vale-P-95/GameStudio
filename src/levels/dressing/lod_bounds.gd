## The levels of detail of one object must measure their distance from the same point. Godot
## takes it from the centre of each mesh box: with centres a few centimetres apart there is a
## distance where neither level is drawn, and a house blinks out while Wren runs towards it.
class_name LodBounds
extends RefCounted


## Gives every part the same box (all of them together, seen from `root`). `parts` are the
## levels of one object, at any depth under `root`. `margin` (m) is for meshes that move.
static func share(root: Node3D, parts: Array, margin := 0.0) -> void:
	var all := AABB()
	var first := true
	for part: GeometryInstance3D in parts:
		var box := _to_root(root, part) * _box_of(part)
		all = box if first else all.merge(box)
		first = false
	for part: GeometryInstance3D in parts:
		# A box turned into the space of the part and back keeps its centre.
		part.custom_aabb = _to_root(root, part).affine_inverse() * all.grow(margin)


## How far the pieces of a group stand from its middle, at most (m). The engine measures the group
## as one thing from there: the nearest piece is this much closer than the distance says.
static func spread(spots: Array[Transform3D]) -> float:
	var box := AABB()
	for i in spots.size():
		var at := spots[i].origin
		box = box.expand(at) if i > 0 else AABB(at, Vector3.ZERO)
	return box.size.length() * 0.5


static func _to_root(root: Node3D, part: Node3D) -> Transform3D:
	var to_root := Transform3D.IDENTITY
	var node: Node = part
	while node != root and node is Node3D:
		to_root = (node as Node3D).transform * to_root
		node = node.get_parent()
	return to_root


static func _box_of(part: GeometryInstance3D) -> AABB:
	if not part is MultiMeshInstance3D:
		return part.get_aabb()
	var many := (part as MultiMeshInstance3D).multimesh
	var one := many.mesh.get_aabb()
	var box := many.get_instance_transform(0) * one
	for i in range(1, many.instance_count):
		box = box.merge(many.get_instance_transform(i) * one)
	return box
