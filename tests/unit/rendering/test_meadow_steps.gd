## Who parts the grass, how wide, and which blows move the air.
extends GdUnitTestSuite


func test_only_heavy_blows_move_the_grass() -> void:
	var light := AttackData.new()
	light.shake = 0.1
	var heavy := AttackData.new()
	heavy.shake = 0.5
	heavy.reach = 3.0
	assert_float(MeadowSteps.gust_of(light)).is_equal(0.0)
	assert_float(MeadowSteps.gust_of(heavy)).is_equal(10.0)


func test_a_body_parts_the_grass_as_wide_as_it_is() -> void:
	var body: Node3D = auto_free(Node3D.new())
	assert_float(MeadowSteps.radius_of(body)).is_equal(MeadowSteps.SOME_RADIUS)
	var holder := CollisionShape3D.new()
	holder.name = "CollisionShape3D"
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.6
	capsule.height = 2.0
	holder.shape = capsule
	body.add_child(holder)
	var wide := 0.6 + MeadowSteps.AROUND_THE_FEET
	assert_float(MeadowSteps.radius_of(body)).is_equal_approx(wide, 0.02)
