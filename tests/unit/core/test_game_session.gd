extends GdUnitTestSuite

const SESSION_SCRIPT := preload("res://src/core/game_session.gd")


class FakeSaveable:
	extends RefCounted
	var value := 0

	func save_state() -> Dictionary:
		return {"value": value}

	func load_state(state: Dictionary) -> void:
		value = int(state.get("value", 0))


func test_collect_and_apply_state_routes_by_key() -> void:
	var session: Node = auto_free(SESSION_SCRIPT.new())
	var a := FakeSaveable.new()
	var b := FakeSaveable.new()
	a.value = 7
	b.value = 3
	session.register_saveable("a", a)
	session.register_saveable("b", b)
	var state: Dictionary = session.collect_state()
	assert_dict(state).is_equal({"a": {"value": 7}, "b": {"value": 3}})
	a.value = 0
	b.value = 0
	session.apply_state({"a": {"value": 9}})
	assert_int(a.value).is_equal(9)
	assert_int(b.value).is_equal(0)


func test_unregister_removes_provider() -> void:
	var session: Node = auto_free(SESSION_SCRIPT.new())
	session.register_saveable("a", FakeSaveable.new())
	session.unregister_saveable("a")
	assert_dict(session.collect_state()).is_empty()


func test_active_slot_follows_save_and_successful_load() -> void:
	var session: Node = auto_free(SESSION_SCRIPT.new())
	session.save_service = SaveService.new("user://test_session_saves")
	session.register_saveable("a", FakeSaveable.new())
	assert_int(session.save_game(2)).is_equal(OK)
	assert_int(session.active_slot).is_equal(2)
	session.active_slot = 0
	assert_bool(session.load_game(1)).is_false()
	assert_int(session.active_slot).is_equal(0)
	assert_bool(session.load_game(2)).is_true()
	assert_int(session.active_slot).is_equal(2)
	session.save_service.delete_slot(2)
	DirAccess.remove_absolute("user://test_session_saves")


func test_missing_or_wrong_part_resets_provider() -> void:
	var session: Node = auto_free(SESSION_SCRIPT.new())
	var a := FakeSaveable.new()
	a.value = 5
	session.register_saveable("a", a)
	session.apply_state({"a": "broken"})
	assert_int(a.value).is_equal(0)


func test_providers_survive_wrong_types() -> void:
	var providers: Array = [
		Journey.new(),
		TravelLog.new(),
		OnboardingState.new(),
		StoryState.new(),
		HintBook.new(),
		MachineState.new(),
		SkillTree.new(),
		Stores.new(),
		Arsenal.new(),
		PropState.new(),
		MapKnowledge.new(),
		Bestiary.new(),
		CobblerOrders.new(),
		Collection.new(),
		auto_free(StillmereArenaState.new()),
	]
	for provider: Object in providers:
		var fresh: Dictionary = provider.save_state()
		var broken := {}
		for key: String in fresh:
			broken[key] = "x" if not fresh[key] is String else 7
		provider.load_state(broken)
		assert_dict(provider.save_state()).is_equal(fresh)
	var journey := Journey.new()
	journey.load_state({"land": 3, "spot": [1]})
	assert_vector(journey.spot).is_equal(Vector3.ZERO)
