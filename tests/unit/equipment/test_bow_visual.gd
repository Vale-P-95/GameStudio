extends GdUnitTestSuite
## A bow taken out of the hand while the drawing arm still follows its string.

const DRAW := 0.5


func test_string_point_of_a_put_away_bow_is_the_last_one() -> void:
	var bow: BowVisual = auto_free(BowVisual.new())
	add_child(bow)
	bow.global_position = Vector3(1.0, 2.0, 3.0)
	bow.draw = DRAW
	var held := bow.string_point()

	remove_child(bow)

	assert_vector(bow.string_point()).is_equal(held)
