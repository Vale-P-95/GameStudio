extends GdUnitTestSuite
## Lessons of the first quarter hour, given once per save.


func test_only_a_parry_by_wren_counts_as_the_first_parry() -> void:
	var state := OnboardingState.new()
	var wren: Node = auto_free(Node.new())
	var other: Node = auto_free(Node.new())
	wren.add_to_group(&"player")
	var info := DamageInfo.new()
	info.target = other
	info.parried = true
	state.on_hit_landed(info)
	assert_bool(state.first_parry_done).is_false()
	info.target = wren
	info.parried = false
	state.on_hit_landed(info)
	assert_bool(state.first_parry_done).is_false()
	info.parried = true
	state.on_hit_landed(info)
	assert_bool(state.first_parry_done).is_true()


func test_the_first_defeat_is_taken_once_and_saved() -> void:
	var state := OnboardingState.new()
	assert_bool(state.take_first_defeat()).is_true()
	assert_bool(state.take_first_defeat()).is_false()
	var other := OnboardingState.new()
	other.load_state(state.save_state())
	assert_bool(other.first_defeat_done).is_true()
	assert_bool(other.first_parry_done).is_false()
