## Banks of the rice terraces of the Eight Vales: the wall stands in front of the ground it holds.
extends GdUnitTestSuite

const LIP := [[0.0, 0.0], [0.0, 6.0], [0.0, 12.0]]
const HIGH := 10.0
const LOW := 9.0
## The valley is on the right of a line that runs towards +Z: on the side of -X.
const SHARP_STEP := 0.4
const FAR_MOUND := 1.0


func _ground(edge: float) -> Callable:
	return func(x: float, _z: float) -> float: return LOW if -x > edge else HIGH


func test_wall_keeps_its_place_on_a_sharp_step() -> void:
	var push := RiceBanks._push_at(RiceBanks._curve(LIP), 6.0, _ground(SHARP_STEP))
	assert_float(push).is_equal_approx(0.0, 0.11)


func test_wall_stands_out_in_front_of_a_mound() -> void:
	var push := RiceBanks._push_at(RiceBanks._curve(LIP), 6.0, _ground(FAR_MOUND))
	assert_float(RiceBanks.WALL_TOP.x + push).is_greater_equal(FAR_MOUND)
	assert_float(push).is_less_equal(RiceBanks.PUSH_MOST)
