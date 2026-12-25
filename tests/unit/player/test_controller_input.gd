extends GdUnitTestSuite
## Pad map and controller edge cases (design/mechanics/meccaniche-di-gioco.md,
## section 3: d-pad and keys 1-4 are the quick tools).


func after_test() -> void:
	HintData.device = InputGlyphs.Device.KEYBOARD


func _pad_buttons(action: StringName) -> Array[int]:
	var out: Array[int] = []
	for event in InputMap.action_get_events(action):
		if event is InputEventJoypadButton:
			out.append((event as InputEventJoypadButton).button_index)
	return out


func test_dpad_matches_the_tool_wheel() -> void:
	var expected := [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_DOWN]
	expected.append(JOY_BUTTON_DPAD_LEFT)
	for slot in expected.size():
		assert_array(_pad_buttons("tool_%d" % (slot + 1))).is_equal([expected[slot]])
	assert_array(_pad_buttons(&"bow")).is_equal([JOY_BUTTON_MISC1])


func test_right_stick_flick_changes_the_lock_target() -> void:
	var flick := InputEventJoypadMotion.new()
	flick.axis = JOY_AXIS_RIGHT_X
	flick.axis_value = 1.0
	assert_bool(flick.is_action_pressed("lock_target_next")).is_true()
	assert_bool(flick.is_action_pressed("lock_target_prev")).is_false()
	flick.axis_value = 0.4
	assert_bool(flick.is_action_pressed("lock_target_next")).is_false()


func test_b_held_while_a_menu_closed_does_not_dodge() -> void:
	var input := PlayerInput.new()
	input.note_read(100, true)
	input.update_dodge_button(true, 0.0)
	input.update_dodge_button(false, 0.05)
	assert_bool(input.dodge_pressed).is_false()
	input.note_read(101, true)
	input.update_dodge_button(true, 0.0)
	input.update_dodge_button(false, 0.05)
	assert_bool(input.dodge_pressed).is_true()


func test_an_empty_slot_never_takes_an_input_in_use() -> void:
	var controls := ControlBindings.new("user://test_controller_input.cfg")
	var jump := ControlBindings.binding(&"jump", true)
	assert_object(ControlBindings.binding(&"walk_toggle", true)).is_null()
	assert_bool(controls.rebind(&"walk_toggle", jump)).is_false()
	assert_bool(InputMap.action_has_event(&"jump", jump)).is_true()
	assert_object(ControlBindings.binding(&"walk_toggle", true)).is_null()


func test_camera_settings_scale_and_invert() -> void:
	var settings := CameraSettings.new("user://unused.cfg")
	settings.invert_y = true
	var turn := PlayerCamera.look_delta(Vector2(1.0, 1.0), 2.0, 1.5, settings)
	assert_vector(turn).is_equal(Vector2(3.0, -3.0))


func test_unplugging_the_pad_in_use_returns_prompts_to_the_keyboard() -> void:
	var glyphs: InputGlyphs = auto_free(InputGlyphs.new())
	add_child(glyphs)
	glyphs.device = InputGlyphs.Device.XBOX
	glyphs.on_joy_connection_changed(0, false)
	assert_int(glyphs.device).is_equal(InputGlyphs.Device.KEYBOARD)
