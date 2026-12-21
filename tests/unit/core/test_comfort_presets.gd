extends GdUnitTestSuite
## First-launch comfort switches (onboarding-15-minuti.md, section 6; I-99).

const PATH := "user://test_comfort_presets.cfg"


func before_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func after_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_each_switch_turns_on_its_group_of_options() -> void:
	var presets := ComfortPresets.new(PATH)
	var settings := AccessibilitySettings.new()
	presets.sight = true
	presets.motion = true
	presets.apply(settings)
	assert_bool(settings.reduce_flashing).is_true()
	assert_float(settings.hitstop_strength).is_less(1.0)
	assert_bool(settings.reduce_camera_motion).is_true()
	assert_float(settings.shake_strength).is_equal(0.0)
	assert_bool(settings.allow_slow_motion).is_false()
	assert_bool(settings.sound_captions).is_false()


func test_switches_left_off_restore_the_default() -> void:
	var presets := ComfortPresets.new(PATH)
	var settings := AccessibilitySettings.new()
	presets.hearing = true
	presets.motion = true
	presets.apply(settings)
	presets.motion = false
	presets.apply(settings)
	var defaults := AccessibilitySettings.new()
	assert_bool(settings.sound_captions).is_true()
	assert_float(settings.shake_strength).is_equal(defaults.shake_strength)
	assert_bool(settings.allow_slow_motion).is_equal(defaults.allow_slow_motion)


func test_the_choice_is_remembered_and_seen_once() -> void:
	var presets := ComfortPresets.new(PATH)
	assert_bool(presets.load_saved()).is_false()
	presets.hearing = true
	presets.save()
	var again := ComfortPresets.new(PATH)
	assert_bool(again.load_saved()).is_true()
	assert_bool(again.hearing).is_true()
	assert_bool(again.sight).is_false()
