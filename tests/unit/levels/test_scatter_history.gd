extends GdUnitTestSuite

const CELL := 4.0
const TREE := {"room": 4.6, "clear": 5.5}
const FERN := {"clear": 0.0}
const LOG := {"bush": {"lying": 12.0}}


## A pool of 3.4 m of radius at the origin: a soft spot when `soft`, else as bare as a path.
func _history(soft: bool) -> ScatterHistory:
	var spot: Array = [0.0, 0.0, 3.4, 1] if soft else [0.0, 0.0, 3.4]
	var cells := {}
	for x in range(-1, 1):
		for z in range(-1, 1):
			cells[Vector2i(x, z)] = not soft
	return ScatterHistory.new(cells, {}, {"trodden_later": [spot]}, CELL)


func _left(history: ScatterHistory, rule: Dictionary, at: Vector3) -> int:
	var spots: Array[Transform3D] = [Transform3D(Basis.IDENTITY, at)]
	var colors: Array[Color] = [Color.WHITE]
	history.drop(rule, spots, colors)
	return spots.size()


func test_a_giant_stands_at_the_edge_of_a_soft_spot_only() -> void:
	var foot := Vector3(0.0, 0.0, -5.3)
	assert_int(_left(_history(true), TREE, foot)).is_equal(1)
	assert_int(_left(_history(false), TREE, foot)).is_equal(0)


func test_nothing_grows_in_a_soft_spot() -> void:
	assert_int(_left(_history(true), TREE, Vector3(1.0, 0.0, 1.0))).is_equal(0)
	assert_int(_left(_history(true), FERN, Vector3(1.0, 0.0, 1.0))).is_equal(0)


func test_a_log_that_would_reach_into_the_pool_goes() -> void:
	assert_int(_left(_history(true), LOG, Vector3(8.0, 0.0, 0.0))).is_equal(0)
	assert_int(_left(_history(true), LOG, Vector3(12.0, 0.0, 0.0))).is_equal(1)
