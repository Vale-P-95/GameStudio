extends GdUnitTestSuite
## A stone beside a path stays solid; one that reaches into the walk lane does not.

const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"


func test_a_stone_on_a_path_leaves_it_closed_and_one_beside_it_does_not() -> void:
	var layout := StillmereLayout.load_file(LAYOUT)
	var lanes := WalkLanes.new(layout)
	var path: Array = layout.paths().values()[0]["pts"]
	var a := Vector2(float(path[0][0]), float(path[0][1]))
	var b := Vector2(float(path[1][0]), float(path[1][1]))
	var middle := a.lerp(b, 0.5)
	assert_bool(lanes.leaves_open(middle, 0.5)).is_false()
	var far := middle + Vector2(5000.0, 0.0)
	assert_bool(lanes.leaves_open(far, 0.5)).is_true()
