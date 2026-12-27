extends GdUnitTestSuite
## The banks of red earth and the fords of Cedar Deep (plate cedar-deep-1-rocce-terreni): they
## stand where a slope is cut beside a way or the river, and nothing of them stops the player.

const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
const HEIGHTS := "res://src/levels/cedar_deep/data/cedar_deep_height.r16"
const SIDE := 1024
const LOW := -4.0
const HIGH := 180.0

var _heights: PackedByteArray
var _layout: StillmereLayout


func before() -> void:
	_heights = FileAccess.get_file_as_bytes(HEIGHTS)
	_layout = StillmereLayout.load_file(LAYOUT)


func _height(x: float, z: float) -> float:
	var col := clampi(roundi(x) + SIDE / 2, 0, SIDE - 1)
	var row := clampi(roundi(z) + SIDE / 2, 0, SIDE - 1)
	return LOW + _heights.decode_u16((row * SIDE + col) * 2) / 65535.0 * (HIGH - LOW)


func test_the_red_banks_stand_on_cut_slopes_off_the_paths() -> void:
	var banks: RedBanks = auto_free(RedBanks.new())
	var spots := banks.find(_layout, _height, [])
	print("red banks: %d" % spots.size())
	assert_int(spots.size()).is_between(20, 400)
	var paths := _layout.paths()
	for spot in spots:
		var up := -Vector2(spot.basis.z.x, spot.basis.z.z).normalized()
		var foot := Vector2(spot.origin.x, spot.origin.z)
		var top := foot + up * 2.3
		assert_float(_height(top.x, top.y) - _height(foot.x, foot.y)).is_greater(0.6)
		for key: String in paths:
			var line: Array = paths[key]["pts"]
			for i in line.size() - 1:
				var a := Vector2(line[i][0], line[i][1])
				var b := Vector2(line[i + 1][0], line[i + 1][1])
				var near := Geometry2D.get_closest_point_to_segment(foot, a, b)
				assert_float(near.distance_to(foot)).is_greater(0.8)


func test_the_stones_lie_only_at_fords_without_a_bridge() -> void:
	var river: Array = _layout.data["river"]["pts"]
	var fords := FordStones.fords(_layout, river)
	assert_int(fords.size()).is_equal(4)
	var stones: FordStones = auto_free(FordStones.new())
	stones.build(_layout, river, _height)
	assert_int(stones.get_child_count()).is_equal(4)


func test_nothing_of_them_is_solid() -> void:
	var banks: RedBanks = auto_free(RedBanks.new())
	banks.build(banks.find(_layout, _height, []), "cedar_deep", {})
	assert_int(banks.get_child_count()).is_greater(0)
	assert_array(banks.find_children("*", "CollisionObject3D", true, false)).is_empty()
