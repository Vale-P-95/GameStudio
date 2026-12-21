extends GdUnitTestSuite
## The single preset screen (I-88, I-99).

const PATH := "user://test_preset_screen.cfg"


func before_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func after_test() -> void:
	get_tree().paused = false
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func _screen(settings: AccessibilitySettings) -> PresetScreen:
	var screen := PresetScreen.new()
	screen.presets = ComfortPresets.new(PATH)
	screen.settings = settings
	add_child(screen)
	return screen


func test_the_screen_waits_then_applies_and_remembers_the_switches() -> void:
	var settings := AccessibilitySettings.new()
	var screen := _screen(settings)
	assert_bool(get_tree().paused).is_true()
	var switches := screen.find_children("*", "CheckButton", true, false)
	assert_int(switches.size()).is_equal(3)
	(switches[2] as CheckButton).button_pressed = true
	screen.confirm()
	assert_bool(get_tree().paused).is_false()
	assert_bool(settings.reduce_camera_motion).is_true()
	assert_bool(ComfortPresets.new(PATH).load_saved()).is_true()
	await get_tree().process_frame
	assert_bool(is_instance_valid(screen)).is_false()


func test_keep_default_leaves_every_option_as_it_was() -> void:
	var settings := AccessibilitySettings.new()
	var screen := _screen(settings)
	(screen.find_children("*", "CheckButton", true, false)[0] as CheckButton).button_pressed = true
	screen.keep_default()
	assert_bool(settings.reduce_flashing).is_false()
	assert_bool(ComfortPresets.new(PATH).load_saved()).is_true()
