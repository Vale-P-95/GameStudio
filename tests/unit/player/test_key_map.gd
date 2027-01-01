extends GdUnitTestSuite
## Keyboard and mouse map after the 21/12/2026 playtest (piano animazioni e
## controlli, PR 1): Space jumps, Alt dodges, Tab opens the book, the middle
## click locks on, X aims the sling, C toggles the slow walk.


func _keys(action: StringName) -> Array[int]:
	var out: Array[int] = []
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			out.append((event as InputEventKey).physical_keycode)
	return out


func _mouse(action: StringName) -> Array[int]:
	var out: Array[int] = []
	for event in InputMap.action_get_events(action):
		if event is InputEventMouseButton:
			out.append((event as InputEventMouseButton).button_index)
	return out


func test_jump_is_space_and_dodge_is_alt() -> void:
	assert_array(_keys(&"jump")).is_equal([KEY_SPACE])
	assert_array(_keys(&"dodge")).is_equal([KEY_ALT])


func test_book_opens_with_tab_and_the_map_with_m() -> void:
	assert_array(_keys(&"bestiary")).is_equal([KEY_TAB])
	assert_array(_keys(&"map")).is_equal([KEY_M])
	assert_str(HintData.key_label(&"bestiary")).is_equal(OS.get_keycode_string(KEY_TAB))


func test_lock_on_is_middle_click_and_sling_is_x() -> void:
	assert_array(_keys(&"lock_on")).is_empty()
	assert_array(_mouse(&"lock_on")).is_equal([MOUSE_BUTTON_MIDDLE])
	assert_array(_keys(&"sling")).is_equal([KEY_X])
	assert_array(_mouse(&"sling")).is_empty()


func test_walk_toggle_is_c() -> void:
	assert_array(_keys(&"walk_toggle")).is_equal([KEY_C])


func test_crouch_is_left_ctrl_and_can_be_changed() -> void:
	assert_array(_keys(&"crouch")).is_equal([KEY_CTRL])
	assert_array(ControlBindings.ACTIONS).contains([&"crouch"])


func test_no_key_or_mouse_button_is_bound_twice() -> void:
	var seen := {}
	for action in InputMap.get_actions():
		if String(action).begins_with("ui_"):
			continue
		for event in InputMap.action_get_events(action):
			var id := ""
			if event is InputEventKey:
				id = "key %d" % (event as InputEventKey).physical_keycode
			elif event is InputEventMouseButton:
				id = "mouse %d" % (event as InputEventMouseButton).button_index
			if id == "":
				continue
			(
				assert_bool(seen.has(id))
				. override_failure_message(
					"%s is bound to %s and %s" % [id, seen.get(id, ""), action]
				)
				. is_false()
			)
			seen[id] = action


func test_mouse_buttons_have_readable_names() -> void:
	assert_str(HintData.mouse_label(MOUSE_BUTTON_MIDDLE)).is_not_equal("Mouse 3")


func test_gamepad_b_still_taps_to_dodge_and_holds_to_sprint() -> void:
	var input := PlayerInput.new()
	input.update_dodge_button(true, 0.0)
	input.update_dodge_button(false, 0.05)
	assert_bool(input.dodge_pressed).is_true()
	input.clear_presses()
	input.update_dodge_button(true, 0.0)
	input.update_dodge_button(true, 0.3)
	assert_bool(input.sprint).is_true()
