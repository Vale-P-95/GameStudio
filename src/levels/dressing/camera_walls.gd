## The walls as they are drawn, for the camera alone. The bodies meet simple boxes, so that nothing
## catches Wren: the beams, the winches and the stones that stick out of them hid her.
class_name CameraWalls
extends RefCounted

## The shapes of the meshes already met: a piece placed ten times has one.
var _shapes: Dictionary[Mesh, ConcavePolygonShape3D] = {}


## A body with the meshes of `model` that `takes` (a name of a mesh node -> bool) lets in, all of
## them without it. It is not in the tree yet: it goes where the model is.
func body_of(model: Node3D, takes := Callable()) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "CameraWalls"
	body.collision_layer = CameraArm.DRAWN_LAYER
	body.collision_mask = 0
	for view: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if view.mesh == null or (takes.is_valid() and not takes.call(String(view.name))):
			continue
		var shape := CollisionShape3D.new()
		shape.shape = _shape_of(view.mesh)
		body.add_child(shape)
		shape.transform = view.transform
		var above := view.get_parent() as Node3D
		while above != null and above != model:
			shape.transform = above.transform * shape.transform
			above = above.get_parent() as Node3D
	return body


## One box around the whole of `model`: for grates and bars, where the camera would go in
## and out of the gaps.
func box_of(model: Node3D) -> StaticBody3D:
	var drawn := body_of(model)
	var around := AABB()
	for shape: CollisionShape3D in drawn.get_children():
		var part := shape.transform * _bounds(shape.shape as ConcavePolygonShape3D)
		around = part if not around.has_volume() else around.merge(part)
		shape.free()
	var box := BoxShape3D.new()
	box.size = around.size
	var only := CollisionShape3D.new()
	only.shape = box
	only.position = around.get_center()
	drawn.add_child(only)
	return drawn


func _bounds(shape: ConcavePolygonShape3D) -> AABB:
	var faces := shape.get_faces()
	var around := AABB(faces[0], Vector3.ZERO)
	for point in faces:
		around = around.expand(point)
	return around


func _shape_of(mesh: Mesh) -> ConcavePolygonShape3D:
	if not _shapes.has(mesh):
		_shapes[mesh] = mesh.create_trimesh_shape()
	return _shapes[mesh]
