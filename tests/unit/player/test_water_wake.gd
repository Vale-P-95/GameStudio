extends GdUnitTestSuite


func test_dry_ground_makes_no_rings() -> void:
	assert_bool(WaterWake.in_water(NAN, 0.0, 0.05, 1.6)).is_false()


func test_wading_makes_rings() -> void:
	assert_bool(WaterWake.in_water(0.4, 0.0, 0.05, 1.6)).is_true()


func test_a_puddle_is_too_shallow() -> void:
	assert_bool(WaterWake.in_water(0.02, 0.0, 0.05, 1.6)).is_false()


func test_too_deep_is_out_of_range() -> void:
	assert_bool(WaterWake.in_water(2.0, 0.0, 0.05, 1.6)).is_false()


func test_a_faster_fall_throws_more_water() -> void:
	var hop := WaterWake.plunge_strength(2.5, 2.5)
	var dive := WaterWake.plunge_strength(12.0, 2.5)
	assert_float(hop).is_between(0.2, 0.5)
	assert_float(dive).is_equal(1.0)
	var small: WaterSplash = auto_free(WaterSplash.burst(Vector3.ZERO, hop))
	var tall: WaterSplash = auto_free(WaterSplash.burst(Vector3.ZERO, dive))
	assert_int(tall.amount).is_greater(small.amount)


func test_a_jump_into_the_water_splashes_once() -> void:
	var player: Player = auto_free(preload("res://src/gameplay/player/player.tscn").instantiate())
	var wake: WaterWake = auto_free(WaterWake.new())
	var world: Node3D = auto_free(Node3D.new())
	add_child(world)
	world.add_child(player)
	player.set_physics_process(false)
	wake.player = player
	add_child(wake)
	wake.set_physics_process(false)
	player.water_surface_y = 0.0
	player.velocity = Vector3(0.0, -6.0, 0.0)
	player.global_position = Vector3(0.0, 0.4, 0.0)
	wake._physics_process(0.016)
	player.global_position = Vector3(0.0, -0.3, 0.0)
	wake._physics_process(0.016)
	wake._physics_process(0.016)
	var splashes := world.get_children().filter(func(n: Node) -> bool: return n is WaterSplash)
	assert_int(splashes.size()).is_equal(1)
