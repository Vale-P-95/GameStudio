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


## One step from rest in calm water, with these forces: what comes of them is all there is to see.
func _after(forces: Callable) -> FloatingHull:
	var hull := _hull()
	var still := _hull()
	still.step(TICK)
	forces.call(hull)
	hull.step(TICK)
	hull.speed -= still.speed
	hull.turning -= still.turning
	return hull


func test_a_push_does_what_the_same_haul_does() -> void:
	var at := Vector3(2.0, 0.1, 0.5)
	var force := Vector3(60.0, 0.0, 100.0)
	var pushed := _after(func(hull: FloatingHull) -> void: hull.push(at, force))
	var hauled := _after(
		func(hull: FloatingHull) -> void:
			hull.haul = force
			hull.haul_at = at
	)
	assert_vector(pushed.speed).is_equal_approx(hauled.speed, Vector3.ONE * 1e-6)
	assert_vector(pushed.turning).is_equal_approx(hauled.turning, Vector3.ONE * 1e-6)
	assert_float(pushed.speed.length()).is_greater(0.0005)


func test_a_push_sideways_moves_the_water_along_too() -> void:
	var force := 100.0
	var hull := _after(
		func(it: FloatingHull) -> void: it.push(it.place * it.weight_at, Vector3(0.0, 0.0, force))
	)
	var heavy := hull.mass * (1.0 + FloatingHull.DRAGGED.z * hull.wetted)
	assert_float(hull.speed.z).is_equal_approx(force / heavy * TICK, 1e-6)


func test_opposite_pushes_at_bow_and_stern_only_turn_it() -> void:
	var hull := _after(
		func(it: FloatingHull) -> void:
			var middle := it.place * it.weight_at
			it.push(middle + Vector3(2.0, 0.0, 0.0), Vector3(0.0, 0.0, 100.0))
			it.push(middle + Vector3(-2.0, 0.0, 0.0), Vector3(0.0, 0.0, -100.0))
	)
	assert_float(Vector2(hull.speed.x, hull.speed.z).length()).is_less(1e-6)
	assert_float(absf(hull.turning.y)).is_greater(0.0005)


func test_pushes_at_one_spot_add_up() -> void:
	var at := Vector3(1.0, 0.1, 0.4)
	var two := _after(
		func(hull: FloatingHull) -> void:
			hull.push(at, Vector3(80.0, 0.0, 0.0))
			hull.push(at, Vector3(0.0, 0.0, 50.0))
	)
	var one := _after(func(hull: FloatingHull) -> void: hull.push(at, Vector3(80.0, 0.0, 50.0)))
	assert_vector(two.speed).is_equal_approx(one.speed, Vector3.ONE * 1e-6)
	assert_vector(two.turning).is_equal_approx(one.turning, Vector3.ONE * 1e-6)


func test_a_push_lasts_one_step() -> void:
	var hull := _hull()
	hull.step(TICK)
	hull.push(hull.place * hull.weight_at, Vector3(0.0, 0.0, 500.0))
	hull.step(TICK)
	var after_push := hull.speed.z
	hull.step(TICK)
	# Only the water acts on it now, and the water slows it.
	assert_float(after_push).is_greater(0.0)
	assert_float(hull.speed.z).is_between(0.0, after_push)
