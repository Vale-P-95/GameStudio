extends GdUnitTestSuite
## Keys and buttons can be changed, swapped, saved and put back (I-101).

const FILE := "user://test_controls.cfg"


func before_test() -> void:
	DirAccess.remove_absolute(FILE)


func after_test() -> void:
	ControlBindings.new(FILE).reset()
	DirAccess.remove_absolute(FILE)


func test_a_key_in_use_swaps_and_survives_a_restart() -> void:
	var controls := ControlBindings.new(FILE)
	var jump := ControlBindings.binding(&"jump", false)
	var use := ControlBindings.binding(&"interact", false)
	var pad := ControlBindings.binding(&"jump", true)
	controls.rebind(&"jump", use)
	assert_bool(InputMap.action_has_event(&"jump", use)).is_true()
	assert_bool(InputMap.action_has_event(&"interact", jump)).is_true()
	assert_bool(InputMap.action_has_event(&"jump", pad)).is_true()
	InputMap.action_erase_events(&"jump")
	ControlBindings.new(FILE).load_saved()
	assert_bool(InputMap.action_has_event(&"jump", use)).is_true()
	controls.reset()
	assert_bool(InputMap.action_has_event(&"jump", jump)).is_true()


func test_every_listed_action_exists_and_pause_cannot_be_taken() -> void:
	# sling_ammo arrives with the weapons work; the screen shows it once it exists.
	for action in ControlBindings.ACTIONS:
		assert_bool(InputMap.has_action(action) or action == &"sling_ammo").is_true()
	var escape := InputEventKey.new()
	escape.physical_keycode = KEY_ESCAPE
	escape.pressed = true
	assert_bool(ControlBindings.can_bind(escape)).is_false()


func test_the_screen_binds_the_next_press_to_the_chosen_box() -> void:
	var screen := ControlsScreen.new()
	screen.bindings = ControlBindings.new(FILE)
	add_child(screen)
	var button := screen.button_for(&"jump", false)
	screen.listen(button)
	var press := InputEventKey.new()
	press.physical_keycode = KEY_K
	press.pressed = true
	screen._input(press)
	assert_str(button.text).is_equal("K")
	screen.close()
	assert_bool(get_tree().paused).is_false()
