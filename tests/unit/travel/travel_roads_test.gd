extends GdUnitTestSuite
## Roads cut into stretches (D-062).

const PATHS := {
	"main": {"kind": "road", "pts": [[0, 0], [20, 0]]},
	"deer": {"kind": "tracking", "pts": [[0, 40], [20, 40]]},
	"lane": {"kind": "punt", "pts": [[0, 80], [20, 80]]},
}
const STRETCH := 4.0
const REACH := 3.0


func test_only_roads_are_kept() -> void:
	var map := TravelRoads.build(PATHS, STRETCH)
	assert_str(map.nearest(Vector2(10, 1), REACH)).starts_with("main:")
	assert_str(map.nearest(Vector2(10, 40), REACH)).is_empty()
	assert_str(map.nearest(Vector2(10, 80), REACH)).is_empty()


func test_stretches_follow_the_length() -> void:
	var map := TravelRoads.build(PATHS, STRETCH)
	assert_str(map.nearest(Vector2(1, 0), REACH)).is_equal("main:0")
	assert_str(map.nearest(Vector2(9, 0), REACH)).is_equal("main:2")
	assert_str(map.nearest(Vector2(10, 5), REACH)).is_empty()
