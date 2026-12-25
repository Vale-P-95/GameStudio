## The relief worked out by the CPU, on a small land: slabs on the left, two textures that meet on
## the right, a slope at the bottom.
extends GdUnitTestSuite

const SIDE := 64
const SLABS := 0
const EARTH := 1
## The slab texture is a metre wide: stone, with a joint 3 cm wide in the middle.
const TEXELS := 100
const DEPTH := 0.05
const REST := 0.8

var _terrain: Terrain3D
var _probe: GroundReliefProbe


func before_test() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	add_child(camera)
	_terrain = auto_free(Terrain3D.new())
	_terrain.material = Terrain3DMaterial.new()
	add_child(_terrain)
	_terrain.set_camera(camera)
	_terrain.region_size = Terrain3D.SIZE_64
	var heights := Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RF)
	for z in range(50, SIDE):
		for x in SIDE:
			heights.set_pixel(x, z, Color(z - 50.0, 0.0, 0.0))
	_terrain.data.import_images([heights, null, null], Vector3.ZERO, 0.0, 1.0)
	for z in SIDE:
		for x in SIDE:
			var paint := SLABS << 27 | EARTH << 22 | (255 << 14 if x >= 32 else 0)
			_terrain.data.set_control(Vector3(x, 0.0, z), paint)
	_probe = _probe_with({})
	_probe.follow(Vector2(10.0, 10.0))


func _layers() -> GroundReliefLayers:
	var layers := GroundReliefLayers.new()
	layers.depth = PackedFloat32Array([DEPTH, 0.02])
	layers.level = PackedFloat32Array([REST, 0.0])
	layers.swell = PackedFloat32Array([0.0, 0.0])
	layers.joints = PackedFloat32Array([1.0, 0.0])
	var probes := Image.create_empty(TEXELS, TEXELS * 2, false, Image.FORMAT_L8)
	probes.fill(Color.WHITE)
	probes.fill_rect(Rect2i(49, 0, 3, TEXELS), Color.BLACK)
	layers.probes = probes
	return layers


## Scale 1 / 0.8 undoes the size that a control without a scale stands for.
func _probe_with(values: Dictionary) -> GroundReliefProbe:
	values["_texture_uv_scale_array"] = PackedFloat32Array([1.25, 1.25])
	values["_texture_detile_array"] = PackedVector2Array([Vector2.ZERO, Vector2.ZERO])
	var probe := GroundReliefProbe.new()
	probe.setup(_terrain.data, 1.0, _layers(), values, null)
	return probe


## Where the joint of the slabs passes, and the way across it.
func _joint() -> Array[Vector2]:
	var lowest := Vector2.ZERO
	var least := INF
	for i in 200:
		for way: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
			var spot := Vector2(10.0, 10.0) + way * i * 0.01
			var lift := _probe.lift(spot)
			if lift < least - 1e-4:
				least = lift
				lowest = spot
	var straight := _probe.lift(lowest + Vector2(0.0, 0.2)) < 0.0
	return [lowest, Vector2.RIGHT if straight else Vector2.DOWN]


func test_stone_stands_over_the_smooth_ground_and_the_joint_under_it() -> void:
	var joint := _joint()
	assert_float(_probe.lift(joint[0])).is_equal_approx(-REST * DEPTH, 0.002)
	assert_float(_probe.lift(joint[0] + joint[1] * 0.2)).is_equal_approx((1.0 - REST) * DEPTH, 1e-4)


func test_a_sole_lies_on_the_stones_whatever_way_it_crosses_the_joint() -> void:
	var joint := _joint()
	for i in 24:
		var way := Vector2.from_angle(i * TAU / 24.0)
		for aside: float in [-0.01, 0.0, 0.01]:
			var up := _probe.rest(joint[0] + joint[1] * aside, way, 0.04)
			assert_float(up).is_equal_approx((1.0 - REST) * DEPTH, 0.001)


func test_between_two_textures_the_higher_one_comes_out() -> void:
	assert_float(_probe.lift(Vector2(40.3, 10.4))).is_equal_approx(0.02, 1e-4)
	# Half way across the square where they meet both are there, whatever their share.
	assert_float(_probe.lift(Vector2(31.5, 10.2))).is_between(0.0099, 0.0201)


func test_no_relief_on_a_slope_nor_outside_the_land() -> void:
	assert_float(_probe.lift(Vector2(10.0, 58.0))).is_equal(0.0)
	assert_float(_probe.lift(Vector2(-300.0, 10.0))).is_equal(0.0)


func test_a_land_that_stretches_its_ground_further_keeps_the_relief_on_the_slope() -> void:
	var spot := Vector2(10.3, 56.3)
	assert_float(_probe.lift(spot)).is_equal(0.0)
	assert_float(absf(_probe_with({"side_view": 0.6}).lift(spot))).is_greater(0.001)


func test_the_relief_under_a_foot_fades_with_the_drawn_one() -> void:
	var stone := _joint()[0] + _joint()[1] * 0.3
	_probe.follow(stone)
	var near := _probe.rest(stone, Vector2.UP, 0.04)
	_probe.follow(stone + Vector2(18.0, 0.0))
	assert_float(_probe.rest(stone, Vector2.UP, 0.04)).is_between(near * 0.2, near * 0.6)
	_probe.follow(stone + Vector2(23.0, 0.0))
	assert_float(_probe.rest(stone, Vector2.UP, 0.04)).is_equal(0.0)
	assert_float(_probe.lift(stone)).is_equal_approx(near, 1e-5)


func test_a_square_kept_in_memory_reads_the_same() -> void:
	var first := _probe.lift(Vector2(31.4, 10.7))
	_probe.lift(Vector2(5.0, 5.0))
	assert_float(_probe.lift(Vector2(31.4, 10.7))).is_equal(first)
	_probe.forget()
	assert_float(_probe.lift(Vector2(31.4, 10.7))).is_equal(first)


func test_the_gain_multiplies_the_relief() -> void:
	var stone := _joint()[0] + _joint()[1] * 0.3
	var half := _probe_with({"gain": 0.5})
	assert_float(half.lift(stone)).is_equal_approx(_probe.lift(stone) * 0.5, 1e-6)


func test_the_blurred_height_is_the_mean_of_the_tile() -> void:
	var layers := _layers()
	assert_float(layers.height(SLABS, Vector2(0.5, 0.5))).is_equal(0.0)
	assert_float(layers.height(SLABS, Vector2(0.5, 0.5), 1.0)).is_between(0.9, 0.99)


func test_a_ray_finds_the_terrain_itself() -> void:
	# DrawnGround tells the land from floors and rocks by the body that the ray has hit.
	_terrain.collision_mode = 3
	await get_tree().physics_frame
	await get_tree().physics_frame
	var query := PhysicsRayQueryParameters3D.create(Vector3(9, 5, 9), Vector3(9, -5, 9))
	var hit := _terrain.get_world_3d().direct_space_state.intersect_ray(query)
	DrawnGround.show_on(_terrain, _probe.rest)
	assert_bool(DrawnGround.holds(hit.get("collider"))).is_true()
	DrawnGround.hide_from(_terrain)
