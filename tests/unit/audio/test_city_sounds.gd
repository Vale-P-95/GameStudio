extends GdUnitTestSuite


func test_the_bell_counts_the_waking_hours() -> void:
	assert_str(ScrivenholdAudio.stroke_of(12)).is_equal("peal")
	assert_str(ScrivenholdAudio.stroke_of(9)).is_equal("toll")
	assert_str(ScrivenholdAudio.stroke_of(2)).is_empty()


func test_rain_is_heard_on_stone_in_the_city() -> void:
	assert_str(RainWeather.bed_path(false, true, 0.9, 1)).contains("rain_stone_02")
	assert_str(RainWeather.bed_path(false, true, 0.2, 0)).contains("rain_stone_light")
	assert_str(RainWeather.bed_path(false, false, 0.9, 0)).contains("forest_rain")
	assert_str(RainWeather.bed_path(true, true, 0.9, 0)).contains("indoor")

# Prova di annullamento.
