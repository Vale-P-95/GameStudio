extends GdUnitTestSuite
## The volume screen opened from the book.

const PATH := "user://test_audio_screen.cfg"


func after_test() -> void:
	get_tree().paused = false
	AudioVolumes.new(PATH).apply()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_moving_a_slider_changes_the_bus_and_is_saved_on_close() -> void:
	var screen := AudioScreen.new()
	screen.volumes = AudioVolumes.new(PATH)
	add_child(screen)
	assert_bool(get_tree().paused).is_true()
	var sliders := screen.find_children("*", "HSlider", true, false)
	assert_int(sliders.size()).is_equal(AudioVolumes.BUSES.size())
	(screen.find_child("Music", true, false) as HSlider).value = 0.0
	assert_bool(AudioServer.is_bus_mute(AudioServer.get_bus_index(&"Music"))).is_true()
	screen.close()
	assert_bool(get_tree().paused).is_false()
	var loaded := AudioVolumes.new(PATH)
	loaded.load_saved()
	assert_float(loaded.value_of(&"Music")).is_equal(0.0)
