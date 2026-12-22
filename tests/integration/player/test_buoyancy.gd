extends GdUnitTestSuite

## A crate of half the density of water settles floating half under the surface.


func test_a_light_crate_floats_half_submerged() -> void:
	var root: Node3D = auto_free(Node3D.new())
	add_child(root)
	var body := RigidBody3D.new()
	body.mass = 500.0
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	body.add_child(shape)
	var buoyancy := Buoyancy.new()
	buoyancy.volume = 1.0
	buoyancy.point_height = 1.0
	buoyancy.points = PackedVector3Array(
		[Vector3(0.5, 0, 0.5), Vector3(-0.5, 0, 0.5), Vector3(0.5, 0, -0.5), Vector3(-0.5, 0, -0.5)]
	)
	body.add_child(buoyancy)
	body.position = Vector3(0, 1.0, 0)
	root.add_child(body)
	for i in 600:
		await get_tree().physics_frame
	assert_float(body.global_position.y).is_between(-0.2, 0.2)
