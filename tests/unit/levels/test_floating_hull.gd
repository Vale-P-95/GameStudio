extends GdUnitTestSuite
## The sums of a thing that floats: it sits as deep as its weight asks, rights itself, leans under
## who stands at its side, follows the waves, and its lines hold it.

const TICK := 1.0 / 60.0

var _wave := 0.0
var _long := 9.0
var _time := 0.0


func before_test() -> void:
	_wave = 0.0
	_time = 0.0


func _hull() -> FloatingHull:
	var hull := FloatingHull.new()
	hull.shape(PackedFloat32Array(TideWorks.BEAMS), 2.75, TideWorks.RISES, TideWorks.RIM)
	hull.weight_at = Vector3(0.0, TideWorks.WEIGHT.y, 0.0)
	hull.gyration = Vector3(0.93, 1.9, 1.9)
	hull.float_at(TideWorks.DRAUGHT)
	hull.surface = func(_i: int, at: Vector2) -> float: return _height(at)
	hull.stream = func(at: Vector2) -> Vector3: return _flow(at)
	hull.place.origin.y = -TideWorks.DRAUGHT
	return hull


func _height(at: Vector2) -> float:
	return _wave * sin(TAU * (at.x / _long - _time / 4.0))


func _flow(at: Vector2) -> Vector3:
	var goes := _height(at) * 2.5
	return Vector3(goes, _wave * -TAU / 4.0 * cos(TAU * (at.x / _long - _time / 4.0)), 0.0)


func _run(hull: FloatingHull, seconds: float) -> Vector2:
	var heights := Vector2(INF, -INF)
	for tick in int(seconds / TICK):
		_time += TICK
		hull.step(TICK)
		heights = Vector2(
			minf(heights.x, hull.place.origin.y), maxf(heights.y, hull.place.origin.y)
		)
	return heights


func _roll(hull: FloatingHull) -> float:
	return rad_to_deg(asin(-hull.place.basis.z.y))


func test_it_sits_as_deep_as_its_weight_asks() -> void:
	var hull := _hull()
	assert_float(hull.mass).is_between(1000.0, 2000.0)
	hull.place.origin.y = 0.0
	_run(hull, 15.0)
	assert_float(hull.place.origin.y).is_equal_approx(-TideWorks.DRAUGHT, 0.005)
	assert_float(hull.speed.length()).is_less(0.005)


func test_it_swings_like_a_small_boat() -> void:
	var periods := _hull().periods()
	assert_float(periods.x).is_between(1.8, 3.5)
	assert_float(periods.y).is_between(0.9, 2.0)


func test_heeled_it_comes_upright() -> void:
	var hull := _hull()
	hull.place.basis = Basis(Vector3.RIGHT, 0.2)
	_run(hull, 1.5)
	assert_float(absf(_roll(hull))).is_greater(0.5)
	_run(hull, 30.0)
	assert_float(absf(_roll(hull))).is_less(0.2)


func test_it_leans_under_who_stands_at_the_side() -> void:
	var hull := _hull()
	hull.load_mass = TideWorks.WREN
	hull.load_at = Vector3(0.0, 0.2, 0.6)
	_run(hull, 20.0)
	assert_float(_roll(hull)).is_between(1.5, 9.0)
	assert_float(hull.place.origin.y).is_less(-TideWorks.DRAUGHT)


func test_higher_waves_move_it_more_and_it_never_flies_off() -> void:
	var swings: Array[float] = []
	for high: float in [0.05, 0.15, 0.35]:
		var hull := _hull()
		for i in TideWorks.BITTS.size():
			var fast := TideWorks.FAST[i] - Vector3(TideWorks.BOAT.x, 0.27, TideWorks.BOAT.y)
			hull.bitts.append(TideWorks.BITTS[i])
			hull.moorings.append(fast)
			hull.lengths.append(fast.distance_to(TideWorks.BITTS[i]) + TideWorks.PLAY)
		hull.float_at(TideWorks.DRAUGHT)
		_wave = high
		_run(hull, 10.0)
		var seen := _run(hull, 40.0)
		swings.append(seen.y - seen.x)
		assert_bool(hull.place.is_finite()).is_true()
		assert_float(Vector2(hull.place.origin.x, hull.place.origin.z).length()).is_less(2.5)
	assert_float(swings[1]).is_greater(swings[0] * 1.5)
	assert_float(swings[2]).is_greater(swings[1] * 1.5)
	# It follows a wave longer than itself, and no more than a little over it.
	assert_float(swings[2]).is_between(0.25, 1.0)


func test_out_of_the_water_it_stands_on_its_feet() -> void:
	var hull := _hull()
	hull.surface = func(_i: int, _at: Vector2) -> float: return -5.0
	hull.stream = func(_at: Vector2) -> Vector3: return Vector3.ZERO
	hull.weight_at.z = TideWorks.WEIGHT.z
	for to: float in [-1.0, 1.0]:
		hull.feet.append(Vector3(to * 2.3, 0.0, 0.0))
		hull.feet.append(Vector3(0.0, 0.1217, to * 1.155))
	hull.bed = -0.6
	_run(hull, 12.0)
	assert_float(_roll(hull)).is_between(4.5, 7.5)
	assert_float(hull.place.origin.y).is_equal_approx(-0.6, 0.04)
	assert_float(hull.speed.length()).is_less(0.01)
