extends GdUnitTestSuite
## Volume sliders and mono output (design/audio/direzione-audio.md).

const PATH := "user://test_audio_volumes.cfg"
const HALF := 0.5


func before_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func after_test() -> void:
	AudioVolumes.new(PATH).apply()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_the_layout_has_every_bus_and_nothing_skips_the_sliders() -> void:
	var sends := {
		&"Music": &"Master",
		&"MusicDuck": &"Music",
		&"SFX": &"Master",
		&"UI": &"SFX",
		&"Ambience": &"Master",
		&"Voice": &"Master",
		&"Sea": &"Ambience",
		&"Gulls": &"Ambience",
		&"Wind": &"Ambience",
		&"Pines": &"Ambience",
		&"Fire": &"Ambience",
		&"Creaks": &"Ambience",
		&"Laundry": &"Ambience",
		&"Rain": &"Ambience",
		&"Cellar": &"Ambience",
		&"Wreck": &"Ambience",
		&"Steps": &"Master",
	}
	for bus: StringName in sends:
		var index := AudioServer.get_bus_index(bus)
		assert_int(index).is_greater(0)
		assert_str(String(AudioServer.get_bus_send(index))).is_equal(String(sends[bus]))


func test_music_ducks_under_the_voice() -> void:
	var duck := AudioServer.get_bus_effect(AudioServer.get_bus_index(&"MusicDuck"), 0)
	assert_str(String((duck as AudioEffectCompressor).sidechain)).is_equal("Voice")


func test_a_half_slider_is_a_quarter_of_the_gain() -> void:
	var volumes := AudioVolumes.new(PATH)
	volumes.set_value(&"Music", HALF)
	var index := AudioServer.get_bus_index(&"Music")
	assert_float(AudioServer.get_bus_volume_linear(index)).is_equal_approx(0.25, 0.001)


func test_zero_mutes_and_moving_back_unmutes() -> void:
	var volumes := AudioVolumes.new(PATH)
	var index := AudioServer.get_bus_index(&"SFX")
	volumes.set_value(&"SFX", 0.0)
	assert_bool(AudioServer.is_bus_mute(index)).is_true()
	volumes.set_value(&"SFX", 1.0)
	assert_bool(AudioServer.is_bus_mute(index)).is_false()


func test_a_silenced_group_keeps_its_level_and_is_remembered() -> void:
	var volumes := AudioVolumes.new(PATH)
	volumes.set_value(&"Gulls", HALF)
	volumes.set_muted(&"Gulls", true)
	volumes.save()
	var loaded := AudioVolumes.new(PATH)
	loaded.load_saved()
	var index := AudioServer.get_bus_index(&"Gulls")
	assert_bool(AudioServer.is_bus_mute(index)).is_true()
	loaded.set_muted(&"Gulls", false)
	assert_bool(AudioServer.is_bus_mute(index)).is_false()
	assert_float(loaded.value_of(&"Gulls")).is_equal(HALF)


func test_values_and_mono_are_remembered() -> void:
	var volumes := AudioVolumes.new(PATH)
	volumes.set_value(&"Ambience", HALF)
	volumes.set_mono(true)
	volumes.save()
	var loaded := AudioVolumes.new(PATH)
	loaded.load_saved()
	assert_float(loaded.value_of(&"Ambience")).is_equal(HALF)
	assert_float(loaded.value_of(&"Voice")).is_equal(1.0)
	assert_bool(loaded.mono).is_true()
	var master := AudioServer.get_bus_index(AudioVolumes.MASTER)
	assert_bool(AudioServer.is_bus_effect_enabled(master, AudioVolumes.MONO_EFFECT)).is_true()
