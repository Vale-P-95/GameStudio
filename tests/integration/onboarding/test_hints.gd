extends GdUnitTestSuite
## Onboarding hints in the test range (onboarding-15-minuti.md, section 5).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hud: Hud
var _director: HintDirector


func before_test() -> void:
	GameSession.hints.load_state({})
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hud = _runner.find_child("Hud")
	_director = _runner.find_child("HintDirector")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 5)


func after_test() -> void:
	GameSession.hints.load_state({})


func test_standing_still_shows_move_and_walking_takes_it_away() -> void:
	_director.idle_time = 0.5
	await PhysicsTicks.run(self, 40)
	assert_str(String(GameSession.hints.current.id)).is_equal("move")
	assert_str(_hud.hint_text()).contains(HintData.key_label(&"move_forward"))
	_player.input.move = Vector2(0, -1)
	await PhysicsTicks.run(self, 20)
	assert_object(GameSession.hints.current).is_null()
	assert_str(_hud.hint_text()).is_empty()


func test_a_hunting_creature_asks_for_lock_on_until_locked() -> void:
	GameSession.hints.load_state({"shown": ["move"]})
	var hodag := _runner.find_child("Hodag") as Creature
	_player.global_position = hodag.global_position + hodag.facing() * 6.0 + Vector3.UP * 0.1
	await PhysicsTicks.run(self, 90)
	assert_bool(GameSession.hints.was_shown(&"lock_on")).is_true()
	_player.lock_on.set_target(hodag)
	await PhysicsTicks.run(self, 2)
	(
		assert_bool(GameSession.hints.current == null or GameSession.hints.current.id != &"lock_on")
		. is_true()
	)


func test_the_help_page_lists_what_was_shown() -> void:
	GameSession.hints.request(&"move")
	GameSession.hints.complete(&"move")
	var text := BestiaryPanel.help_bbcode(GameSession.hints, TranslationServer.translate)
	assert_str(text).contains(HintData.key_label(&"move_forward"))
