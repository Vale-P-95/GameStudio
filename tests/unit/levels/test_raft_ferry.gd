extends GdUnitTestSuite
## The sums of the raft: what it weighs, how it sits and how much her arms can do to it.

const TICK := 1.0 / 60.0


func _raft() -> FloatingHull:
	var raft := RaftFerry.make_hull()
	raft.surface = func(_i: int, _at: Vector2) -> float: return 0.0
	raft.stream = func(_at: Vector2) -> Vector3: return Vector3.ZERO
	raft.place.origin.y = RaftFerry.DECK - RaftFerry.DEEP
	return raft


func test_it_floats_on_half_of_its_casks() -> void:
	var raft := _raft()
	assert_float(raft.mass).is_between(700.0, 900.0)
	raft.load_mass = TideWorks.WREN
	raft.load_at = Vector3(0.0, 0.6, 0.0)
	for tick in 1200:
		raft.step(TICK)
	var deck := raft.place.origin.y + RaftFerry.DEEP
	assert_float(deck).is_between(0.59, 0.61)


func test_it_leans_toward_her_but_little() -> void:
	var raft := _raft()
	raft.load_mass = TideWorks.WREN
	raft.load_at = Vector3(0.0, 0.6, RaftFerry.STAND.z)
	for tick in 1200:
		raft.step(TICK)
	assert_float(rad_to_deg(absf(asin(raft.place.basis.z.y)))).is_between(0.5, 3.0)


func test_an_armful_is_worth_its_mean_pull() -> void:
	var sum := 0.0
	var most := 0.0
	for i in 1000:
		var now := RaftFerry.effort((i + 0.5) / 1000.0)
		sum += now / 1000.0
		most = maxf(most, now)
	assert_float(sum).is_equal_approx(1.0, 0.01)
	assert_float(most).is_less(1.7)


func test_left_to_itself_the_water_stops_it() -> void:
	var raft := _raft()
	raft.speed.x = 1.4
	for tick in 60 * 4:
		raft.step(TICK)
	assert_float(raft.speed.x).is_between(0.3, 1.0)
	assert_float(raft.place.origin.x).is_between(2.5, 5.0)
