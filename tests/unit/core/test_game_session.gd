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
