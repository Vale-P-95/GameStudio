extends GdUnitTestSuite
## What the kelpie decides (KelpieMind): the invitation, the hold of its hide, the charge and
## the bridle.

var _mind: KelpieMind


func before_test() -> void:
	_mind = KelpieMind.new()


func _run(seconds: float, apart: float, at_home := false) -> void:
	var left := seconds
	while left > 0.0:
		_mind.think(0.1, apart, at_home)
		left -= 0.1


func _invite() -> void:
	_run(0.1, 10.0)
	_run(KelpieMind.LOOK_TIME + 0.1, 10.0)
	_run(0.1, 3.0)


func test_it_grazes_until_someone_comes_near() -> void:
	_run(30.0, 40.0, true)
	assert_int(_mind.state).is_equal(KelpieMind.State.GRAZING)


func test_it_looks_comes_and_kneels() -> void:
	_invite()
	assert_int(_mind.state).is_equal(KelpieMind.State.INVITING)


func test_walking_away_breaks_the_invitation_without_a_charge() -> void:
	_invite()
	_run(KelpieMind.RISE_TIME + 0.3, KelpieMind.GIVE_UP + 1.0)
	assert_int(_mind.state).is_equal(KelpieMind.State.RETURNING)


func test_touching_its_hide_takes_hold() -> void:
	_invite()
	_run(KelpieMind.TOUCH_TIME + 0.2, 0.8)
	assert_int(_mind.state).is_equal(KelpieMind.State.DRAGGING)


func test_waiting_beside_it_without_mounting_makes_it_rear_and_charge() -> void:
	_invite()
	_run(KelpieMind.PATIENCE + KelpieMind.RISE_TIME + 0.5, 3.0)
	assert_int(_mind.state).is_equal(KelpieMind.State.REARING)
	_run(KelpieMind.REAR_TIME + 0.2, 3.0)
	assert_int(_mind.state).is_equal(KelpieMind.State.CHARGING)


func test_the_bridle_is_taken_only_while_its_head_is_down() -> void:
	_mind.provoke()
	assert_bool(_mind.take_bridle()).is_false()
	_run(KelpieMind.REAR_TIME + 0.2, 4.0)
	_mind.stumble()
	assert_bool(_mind.take_bridle()).is_true()
	assert_int(_mind.state).is_equal(KelpieMind.State.BRIDLED)


func test_quick_blows_break_the_hold() -> void:
	_mind.mount()
	var outcome := KelpieMind.Drag.HELD
	for i in KelpieMind.STRUGGLE_NEEDED + 2:
		if outcome == KelpieMind.Drag.HELD:
			outcome = _mind.drag(0.1, 1, false)
	assert_int(outcome).is_equal(KelpieMind.Drag.FREED)


func test_slow_blows_fade_and_the_pool_closes() -> void:
	_mind.mount()
	var outcome := KelpieMind.Drag.HELD
	var tick := 0
	while outcome == KelpieMind.Drag.HELD:
		outcome = _mind.drag(0.1, 1 if tick % 20 == 0 else 0, false)
		tick += 1
	assert_int(outcome).is_equal(KelpieMind.Drag.DROWNED)


func test_it_cannot_be_mounted_once_bridled() -> void:
	_mind.go(KelpieMind.State.BRIDLED)
	_mind.mount()
	assert_int(_mind.state).is_equal(KelpieMind.State.BRIDLED)
