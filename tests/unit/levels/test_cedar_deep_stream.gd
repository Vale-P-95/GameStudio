extends GdUnitTestSuite
## The bed of the Cedar Run (design/levels/cedar-deep/gen_stream.py): the water always goes down,
## the fall stands where the ground really drops, and no stone lies on a path or hangs in the air.

const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
const STONES := "res://src/levels/cedar_deep/data/cedar_deep_stream_boulders.json"
const HEIGHTS := "res://src/levels/cedar_deep/data/cedar_deep_height.r16"
const SIDE := 1024
const LOW := -4.0
const HIGH := 180.0
## Shortest half height of the boulder models at size 1.
const HALF_TALL := 0.66
## The trodden middle of a path (m).
const TREAD := 0.6

var _heights: PackedByteArray
var _layout: Dictionary
var _stones: Array


func before() -> void:
	_heights = FileAccess.get_file_as_bytes(HEIGHTS)
	_layout = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	_stones = JSON.parse_string(FileAccess.get_file_as_string(STONES))["boulders"]


func _height(x: float, z: float) -> float:
	var col := clampi(roundi(x) + SIDE / 2, 0, SIDE - 1)
	var row := clampi(roundi(z) + SIDE / 2, 0, SIDE - 1)
	return LOW + _heights.decode_u16((row * SIDE + col) * 2) / 65535.0 * (HIGH - LOW)


func test_every_fall_stands_on_a_real_drop() -> void:
	var falls: Array = _layout["falls"]
	# The stream has one, the spring of the hollow a fall and two trickles.
	assert_int(falls.size()).is_equal(4)
	for fall: Array in falls:
		var way := Vector2.from_angle(PI / 2.0 - deg_to_rad(float(fall[3])))
		var at := Vector2(float(fall[0]), float(fall[2]))
		var above := at - way * 2.0
		var below := at + way * 4.0
		var drop := _height(above.x, above.y) - _height(below.x, below.y)
		var spot := "fall at (%.1f, %.1f)" % [fall[0], fall[2]]
		assert_float(drop).override_failure_message(spot).is_greater(float(fall[5]) * 0.8)


func test_no_stone_of_the_stream_hangs_or_is_buried() -> void:
	for stone: Array in _stones:
		var ground := _height(float(stone[1]), float(stone[3]))
		var reach := float(stone[5])
		# The stones of the fall are stacked on each other.
		if float(stone[3]) > 101.0 and float(stone[3]) < 112.0:
			continue
		var spot := "stone at (%.1f, %.1f)" % [stone[1], stone[3]]
		(
			assert_float(float(stone[2]) - reach * HALF_TALL)
			. override_failure_message(spot + " hangs in the air")
			. is_less(ground + 0.35)
		)
		(
			assert_float(float(stone[2]) + reach)
			. override_failure_message(spot + " is under the ground")
			. is_greater(ground - 0.05)
		)


func test_the_stones_leave_the_paths_free() -> void:
	for key: String in _layout["paths"]:
		var path: Dictionary = _layout["paths"][key]
		if path["kind"] == "rope":
			continue
		var points: Array = path["pts"]
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			for stone: Array in _stones:
				var at := Vector2(float(stone[1]), float(stone[3]))
				var gap := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b))
				if gap < TREAD + float(stone[5]) * 0.6:
					fail("%s: stone at %s, %.2f m from the path" % [key, at, gap])
					return
