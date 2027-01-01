## The pictures that fill the video memory in harbour_ballast add up to what its rows say.
extends GdUnitTestSuite

const Ballast := preload("res://tools/godot/harbour_ballast.gd")


func test_every_step_is_as_heavy_as_it_says() -> void:
	assert_int(Ballast.pictures_for(0)).is_equal(0)
	var image := Image.create_empty(Ballast.SIDE, Ballast.SIDE, false, Image.FORMAT_RGBA8)
	for step in Ballast.STEPS:
		var bytes := Ballast.pictures_for(step) * image.get_data_size()
		assert_int(bytes).is_equal(step * 1048576)
