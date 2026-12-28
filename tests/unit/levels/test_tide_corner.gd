## Levels of detail of the seaweed on the shore of the harbour.
extends GdUnitTestSuite

const UNTIL: PackedFloat32Array = [8.0, 25.0]


func test_every_distance_has_a_level() -> void:
	for step in 400:
		var distance := step * 0.1
		var drawn := 0
		for level in 3:
			var reach := TideCorner.level_range(level, UNTIL)
			if distance >= reach.x and (reach.y == 0.0 or distance < reach.y):
				drawn += 1
		assert_int(drawn).is_greater(0)


func test_last_level_never_ends() -> void:
	assert_float(TideCorner.level_range(2, UNTIL).y).is_equal(0.0)
