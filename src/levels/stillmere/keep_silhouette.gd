## The keep of Wyrmcrest (F01) as the far silhouette of the slice: round tower, wall and
## pennant on the crag, seen across the lake as in concept 04. Flat colours, no texture; the real
## keep comes with its land. Towers and walls are solid: the keep road leads up to them.
class_name KeepSilhouette
extends RefCounted

const AT := Vector2(430.0, -440.0)
const STONE := Color("#7D837C")
const SHADE := Color("#666C69")
const ROOF := Color("#5C5750")
const CLOTH := Color("#8E4A3C")


## `ground` is a Callable(x, z) -> height.
static func create(ground: Callable) -> Node3D:
	var root := Node3D.new()
	root.name = "KeepSilhouette"
	root.position = Vector3(AT.x, float(ground.call(AT.x, AT.y)) - 2.0, AT.y)
	# Turned to face the village.
	root.rotation.y = atan2(-235.0 - AT.x, 80.0 - AT.y)
	var solid := StaticBody3D.new()
	solid.name = "Solid"
	solid.collision_layer = StillmereWorld.LAYER_WORLD
	root.add_child(solid)
	_tower(root, Vector3.ZERO, 9.0, 30.0)
	_tower(root, Vector3(-22.0, -7.5, 4.0), 5.5, 24.5)
	_tower(root, Vector3(20.0, -3.0, 6.0), 4.5, 16.0)
	_wall(root, Vector3(-11.0, 4.5, 5.0), Vector3(20.0, 16.0, 3.0), SHADE)
	_wall(root, Vector3(10.0, 5.0, 6.0), Vector3(19.0, 12.0, 3.0), STONE)
	for i in 14:
		var x := -20.0 + 3.0 * i
		_box(root, Vector3(x, 13.2 if x < 0.0 else 11.7, 5.5), Vector3(1.5, 1.6, 3.2), STONE)
	_box(root, Vector3(0.0, 40.0, 0.0), Vector3(0.5, 16.0, 0.5), ROOF)
	_box(root, Vector3(4.0, 45.5, 0.0), Vector3(8.0, 3.6, 0.3), CLOTH)
	return root


static func _tower(root: Node3D, at: Vector3, radius: float, height: float) -> void:
	var shaft := CylinderMesh.new()
	shaft.top_radius = radius * 0.92
	shaft.bottom_radius = radius * 1.1
	shaft.height = height
	shaft.radial_segments = 12
	shaft.rings = 1
	_add(root, shaft, at + Vector3.UP * height * 0.5, STONE)
	var drum := CylinderShape3D.new()
	drum.radius = shaft.bottom_radius
	drum.height = height
	_stop(root, drum, at + Vector3.UP * height * 0.5)
	var crown := CylinderMesh.new()
	crown.top_radius = radius * 1.12
	crown.bottom_radius = radius * 1.0
	crown.height = 2.2
	crown.radial_segments = 12
	crown.rings = 1
	_add(root, crown, at + Vector3.UP * (height + 1.0), SHADE)
	for i in 8:
		var way := Vector2.from_angle(TAU * i / 8.0) * radius
		var merlon := at + Vector3(way.x, height + 3.0, way.y)
		_box(root, merlon, Vector3.ONE * radius * 0.3, STONE)


static func _wall(root: Node3D, at: Vector3, size: Vector3, colour: Color) -> void:
	_box(root, at, size, colour)
	var shape := BoxShape3D.new()
	shape.size = size
	_stop(root, shape, at)


static func _stop(root: Node3D, shape: Shape3D, at: Vector3) -> void:
	var part := CollisionShape3D.new()
	part.shape = shape
	part.position = at
	root.get_node("Solid").add_child(part)


static func _box(root: Node3D, at: Vector3, size: Vector3, colour: Color) -> void:
	var box := BoxMesh.new()
	box.size = size
	_add(root, box, at, colour)


static func _add(root: Node3D, mesh: PrimitiveMesh, at: Vector3, colour: Color) -> void:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = colour
	paint.roughness = 1.0
	paint.metallic_specular = 0.0
	mesh.material = paint
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = at
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(part)
