extends GdUnitTestSuite
## Nets in the water on a sloping beach of their own: corks up and leads down, the sea moves them,
## she pushes them, and in the dry they cost nothing.

const TICK := 1.0 / 60.0
const BED := -2.0
const SLOPE := 0.08
const HURRY := 6

var _sea: HarbourSea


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
			map.set_pixel(i, j, Color(x / 3.5, 1.0, 0.0, _bed(x)))
	_sea.map = map
	_sea.level = 0.0
	_sea.swell = 0.0
	add_child(_sea)
	_sea.alive = true
	_sea.set_process(false)
	var eye := Camera3D.new()
	_sea.add_child(eye)
	eye.make_current()
	eye.position = Vector3(8.0, 2.0, 6.0)


func after_test() -> void:
	_sea.free()


func _bed(x: float) -> float:
	return BED + SLOPE * x


func _run(seconds: float) -> void:
	for tick in int(seconds / TICK):
		await get_tree().physics_frame


## A net across the slope at `x`, its upper corners held at `top` when it hangs from stakes.
func _net(x: float, top: float, floats: bool) -> SeaNet:
	var net := SeaNet.new()
	net.sea = _sea
	net.stream = _sea.stream
	net.floats = floats
	_sea.add_child(net)
	var from := Vector3(x, top, -2.8)
	var to := Vector3(x, top, 2.8)
	net.held[0] = from
	net.held[SeaNet.ALONG - 1] = to
	net.lay(from, to)
	return net


func test_corks_hold_it_up_and_leads_keep_it_down() -> void:
	var net := _net(2.0, 0.0, true)
	await _run(8.0)
	assert_float(net.knot(5, 0).y).is_between(-0.15, 0.03)
	assert_float(net.knot(5, SeaNet.DOWN - 1).y).is_between(-1.6, -1.1)


func test_the_waves_move_it_and_never_tear_it() -> void:
	_sea.swell = 0.35
	var net := _net(2.0, 0.0, true)
	await _run(3.0)
	var seen := Vector2(INF, -INF)
	var longest := 0.0
	for i in 300:
		await _run(TICK)
		var knot := net.knot(5, SeaNet.DOWN - 1)
		seen = Vector2(minf(seen.x, knot.x), maxf(seen.y, knot.x))
		for along in SeaNet.ALONG - 1:
			for down in SeaNet.DOWN:
				longest = maxf(
					longest, net.knot(along, down).distance_to(net.knot(along + 1, down))
				)
	assert_float(seen.y - seen.x).is_greater(0.1)
	assert_float(longest).is_less(net.long / (SeaNet.ALONG - 1) * 1.35)


func test_dry_and_still_it_sleeps_until_the_sea_is_back() -> void:
	_sea.level = -2.0
	var net := _net(8.0, 0.0, false)
	await _run(20.0)
	assert_bool(net.asleep).is_true()
	var steps := net.steps
	await _run(2.0)
	assert_int(net.steps).is_equal(steps)
	for down in SeaNet.DOWN:
		assert_float(net.knot(5, down).y).is_greater(_bed(8.0))
	_sea.level = -0.6
	_sea.swell = 0.2
	await _run(1.0)
	assert_bool(net.asleep).is_false()


func test_she_pushes_it_out_of_her_way() -> void:
	var net := _net(2.0, 0.0, true)
	await _run(4.0)
	var her := Node3D.new()
	_sea.add_child(her)
	var knot := net.knot(5, 2)
	her.position = Vector3(knot.x + 0.1, _bed(2.0), knot.z)
	net.wren = her
	await _run(1.0)
	var off := net.knot(5, 2) - her.position
	assert_float(Vector2(off.x, off.z).length()).is_greater(SeaNet.WREN - 0.02)
