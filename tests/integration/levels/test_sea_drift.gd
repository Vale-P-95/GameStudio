extends GdUnitTestSuite
## Things the sea takes, on a sloping beach of their own with the real waves: what floats and what
## sinks, what goes ashore, what the falling tide leaves dry, and how little what lies still costs.

const TICK := 1.0 / 60.0
## The bed at x = 0 (m), and how much it rises for each metre toward +x.
const BED := -2.0
const SLOPE := 0.08

## Times faster than true that the sea goes, with the same steps.
const HURRY := 6

var _sea: HarbourSea
var _drift: SeaDrift


func before() -> void:
	Engine.physics_ticks_per_second = 60 * HURRY
	Engine.time_scale = HURRY


func after() -> void:
	Engine.physics_ticks_per_second = 60
	Engine.time_scale = 1.0


func before_test() -> void:
	_sea = HarbourSea.new()
	var map := Image.create_empty(HarbourSea.SIDE, HarbourSea.SIDE, false, Image.FORMAT_RGBAF)
	for j in HarbourSea.SIDE:
		for i in HarbourSea.SIDE:
			var x := HarbourSea.CORNER.x + i + 0.5
			var breaks := smoothstep(14.0, 20.0, x)
			map.set_pixel(i, j, Color(x / 3.5, lerpf(1.0, 0.5, breaks), breaks, _bed(x)))
	_sea.map = map
	_sea.level = 0.0
	_sea.swell = 0.0
	add_child(_sea)
	_sea.alive = true
	_sea.set_process(false)
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(120.0, 2.0, 60.0)
	shape.shape = box
	ground.add_child(shape)
	ground.rotation.z = atan(SLOPE)
	ground.position = Vector3(0.0, BED, 0.0) - ground.basis.y
	_sea.add_child(ground)
	_drift = SeaDrift.new()
	_drift.set_up(_sea, _sea.stream)
	_sea.add_child(_drift)
	var eye := Camera3D.new()
	_sea.add_child(eye)
	eye.make_current()
	eye.position = Vector3(8.0, 2.0, 6.0)


func after_test() -> void:
	_sea.free()


func _bed(x: float) -> float:
	return BED + SLOPE * x


func _drop(kind: String, x: float, z := 0.0, over := 0.3) -> DriftingBody:
	return _drift.drop(kind, Transform3D(Basis.IDENTITY, Vector3(x, _sea.level + over, z)))


func _run(seconds: float) -> void:
	for tick in int(seconds / TICK):
		await get_tree().physics_frame


func test_each_floats_or_sinks_as_its_weight_asks() -> void:
	var cask := _drop("botte vuota", 2.0)
	var wine := _drop("botte di vino", 4.0, 2.0)
	var fish := _drop("botte di pesce salato", 2.0, 4.0)
	var salt := _drop("sacco di sale", 4.0, -2.0)
	var plank := _drop("asse", 2.0, -4.0)
	await _run(8.0)
	# The empty one rides high, the one full of wine is nearly all under.
	assert_float(cask.position.y).is_greater(0.1)
	assert_float(cask.wetted).is_between(0.08, 0.4)
	assert_float(wine.wetted).is_greater(0.8)
	assert_float(wine.position.y).is_between(-0.4, 0.0)
	assert_float(plank.position.y).is_between(-0.04, 0.03)
	for sunk: DriftingBody in [fish, salt]:
		assert_float(sunk.position.y).is_less(_bed(sunk.position.x) + 0.5)
	for thing in _drift.things:
		assert_bool(thing.global_transform.is_finite()).is_true()


func test_a_crate_fills_and_settles() -> void:
	var crate := _drop("cassa vuota", 2.0)
	await _run(2.0)
	var high := crate.position.y
	await _run(25.0)
	assert_float(crate.flooded).is_greater(0.3)
	assert_float(crate.position.y).is_less(high - 0.06)
	# Wood floats all the same.
	assert_float(crate.position.y).is_greater(-0.4)


func test_the_waves_bring_it_in_and_the_ebb_leaves_it_dry() -> void:
	_sea.swell = 0.22
	var cask := _drop("botte vuota", 17.0)
	await _run(12.0)
	assert_float(cask.position.x).is_greater(17.3)
	for tick in 600:
		_sea.level -= 0.9 / 600.0
		await _run(TICK)
	await _run(6.0)
	assert_bool(cask.sleeping).is_true()
	assert_float(cask.position.y).is_between(
		_bed(cask.position.x) + 0.2, _bed(cask.position.x) + 0.55
	)
	# The water that comes back takes it again.
	var lay := cask.position
	for tick in 600:
		_sea.level += 0.9 / 600.0
		await _run(TICK)
	await _run(3.0)
	assert_float(cask.position.distance_to(lay)).is_greater(0.15)


## On the front of a wave it comes up with it and goes down with it: no air is seen under it.
func test_the_water_never_leaves_it_hanging() -> void:
	_sea.swell = 0.35
	var cask := _drop("botte vuota", 2.0, 0.0, 0.1)
	await _run(4.0)
	var gap := -INF
	for i in 600:
		await _run(TICK)
		var at := cask.position
		var top := _sea.level + _sea.waves_at(Vector2(at.x, at.z), _sea.time)
		gap = maxf(gap, at.y - 0.35 - top)
	assert_float(gap).is_less(0.0)


func test_what_is_struck_moves_what_it_meets() -> void:
	var near := _drop("botte vuota", 2.0)
	var still := _drop("botte vuota", 2.0, 1.1)
	await _run(3.0)
	var was := still.position.z
	near.linear_velocity += Vector3(0.0, 0.0, 2.5)
	await _run(1.5)
	assert_float(still.position.z).is_greater(was + 0.1)


func test_only_the_nearest_are_worked_out() -> void:
	_sea.swell = 0.22
	for i in 12:
		_drop("botte vuota", 2.0 + (i % 4) * 1.5, (i / 4) * 2.0 - 2.0)
	_drop("botte vuota", -40.0)
	await _run(3.0)
	var ways := _drift.things.map(func(thing: DriftingBody) -> int: return thing.way)
	assert_int(ways.count(DriftingBody.Way.FREE)).is_less_equal(SeaDrift.MOST)
	assert_int(ways.count(DriftingBody.Way.RIDING)).is_greater_equal(5)
	# The far one still goes up and down with the waves.
	var far := _drift.things[12]
	var seen := Vector2(INF, -INF)
	for i in 30:
		await _run(0.1)
		seen = Vector2(minf(seen.x, far.position.y), maxf(seen.y, far.position.y))
	assert_float(seen.y - seen.x).is_greater(0.2)
