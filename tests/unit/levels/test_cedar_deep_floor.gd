extends GdUnitTestSuite
## The uneven floor of Cedar Deep (design/levels/cedar-deep/gen_floor.py): mounds and hollows under
## the trees, but paths, offering stump and clues of the leshy stay where a walker can reach them.

const LAYOUT := "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
const HEIGHTS := "res://src/levels/cedar_deep/data/cedar_deep_height.r16"
const SIDE := 1024
const LOW := -4.0
const HIGH := 180.0
const RING := Vector2(-190.0, 250.0)
## Steepest ground that the player walks up: 40 degrees.
const WALKABLE := 0.84
## What the walk of the three woodcutters allows between two metres.
const EASY := 0.5
const WOODCUTTERS: Array[Vector2] = [
	Vector2(-196.0, 246.0),
	Vector2(-191.5, 246.4),
	Vector2(-186.0, 247.6),
	Vector2(-177.0, 260.5),
	Vector2(-166.5, 270.5),
	Vector2(-163.0, 284.0),
]

var _heights: PackedByteArray


func before() -> void:
	_heights = FileAccess.get_file_as_bytes(HEIGHTS)


func _height(x: float, z: float) -> float:
	var col := clampi(roundi(x) + SIDE / 2, 0, SIDE - 1)
	var row := clampi(roundi(z) + SIDE / 2, 0, SIDE - 1)
	return LOW + _heights.decode_u16((row * SIDE + col) * 2) / 65535.0 * (HIGH - LOW)


func _steepest(points: Array[Vector2]) -> float:
	var worst := 0.0
	for i in points.size() - 1:
		var steps := maxi(1, int(points[i].distance_to(points[i + 1]) / 2.0))
		for s in steps:
			var a := points[i].lerp(points[i + 1], float(s) / steps)
			var b := points[i].lerp(points[i + 1], float(s + 1) / steps)
			var rise := absf(_height(b.x, b.y) - _height(a.x, a.y))
			worst = maxf(worst, rise / a.distance_to(b))
	return worst


func test_the_wood_of_the_leshy_is_not_flat() -> void:
	# How far each point is from the mean of the eight metres around it, on average.
	var sum := 0.0
	var count := 0
	for x in range(-290, -90, 7):
		for z in range(150, 350, 7):
			if Vector2(x, z).distance_to(RING) > 110.0:
				continue
			var mean := 0.0
			for k in 8:
				var way := Vector2.from_angle(TAU * k / 8.0) * 4.0
				mean += _height(x + way.x, z + way.y) / 8.0
			sum += absf(_height(x, z) - mean)
			count += 1
	assert_float(sum / count).is_greater(0.12)


func test_the_paths_of_the_forest_can_be_walked() -> void:
	var paths := StillmereLayout.load_file(LAYOUT).paths()
	for key: String in ["yard_to_loop", "leshy_loop", "loop_to_glen", "glen_to_camp"]:
		var points: Array[Vector2] = []
		for point: Array in paths[key]["pts"]:
			points.append(Vector2(point[0], point[1]))
		assert_float(_steepest(points)).override_failure_message(key).is_less(WALKABLE)


func test_the_woodcutters_walk_out_on_even_ground() -> void:
	assert_float(_steepest(WOODCUTTERS)).is_less(EASY)


func test_the_ground_around_the_offering_stump_is_level() -> void:
	var middle := _height(RING.x, RING.y)
	for k in 8:
		var at := RING + Vector2.from_angle(TAU * k / 8.0) * 4.0
		assert_float(absf(_height(at.x, at.y) - middle)).is_less(1.0)
