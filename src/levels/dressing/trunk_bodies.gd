## What stops the player at the trees of a land: one body for each cell, with shared shapes.
class_name TrunkBodies
extends RefCounted

## Height of the cylinder of a trunk, and step of its radius (m).
const HEIGHT := 12.0
const STEP := 0.1

var _shapes: Dictionary[Vector2, CylinderShape3D] = {}


## The colliders that stop the player at the trunks of a cell: standing cylinders, `trunk` metres of
## radius at scale 1 (and a wide `foot`), or boxes along the logs that lie on the ground.
func body(part: MultiMeshInstance3D, trees: Array[Transform3D], spec: Dictionary) -> StaticBody3D:
	var radius := float(spec["trunk"])
	var found := StaticBody3D.new()
	found.name = "%s_trunks" % part.name
	found.collision_layer = LandDressing.LAYER_WORLD
	found.position = part.position
	for at in trees:
		var size := at.basis.y.length()
		var shape := CollisionShape3D.new()
		if spec.has("lying"):
			var box := BoxShape3D.new()
			box.size = Vector3(float(spec["lying"]), radius * 1.7, radius * 1.7) * size
			shape.shape = box
			shape.basis = at.basis.orthonormalized()
			shape.position = at.origin + at.basis.y * radius * 0.74
		else:
			# The cylinder starts a metre under the ground: a low stump still stands out of it.
			var tall := float(spec.get("trunk_height", HEIGHT / size)) * size + 1.0
			shape.shape = _shape(snappedf(radius * size, STEP), snappedf(tall, 0.1))
			shape.position = at.origin + Vector3.UP * (tall * 0.5 - 1.0)
		found.add_child(shape)
		if spec.has("foot"):
			found.add_child(foot(at, spec["foot"]))
	return found


## The wide foot of a giant tree, so that nobody walks inside the wood of its roots. `wide`: radius
## and height over the origin of the tree, at scale 1 (m).
func foot(at: Transform3D, wide: Array) -> CollisionShape3D:
	var size := at.basis.y.length()
	var tall := float(wide[1]) * size + 1.0
	var shape := CollisionShape3D.new()
	shape.shape = _shape(snappedf(float(wide[0]) * size, STEP), snappedf(tall, 0.1))
	shape.position = at.origin + Vector3.UP * (tall * 0.5 - 1.0)
	return shape


func _shape(radius: float, tall: float) -> CylinderShape3D:
	var key := Vector2(radius, tall)
	if not _shapes.has(key):
		var shape := CylinderShape3D.new()
		shape.radius = radius
		shape.height = tall
		_shapes[key] = shape
	return _shapes[key]
