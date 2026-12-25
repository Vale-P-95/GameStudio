extends GdUnitTestSuite
## Flesh swings when the bone changes speed, overshoots, and always comes to rest.

const FREQUENCY := 1.9
const DAMPING := 0.2
const STEP := 1.0 / 60.0


func _swing(spring: PoseSpring, steps: int, step := STEP) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in steps:
		spring.step(step, FREQUENCY, DAMPING)
		out.append(spring.offset.x)
	return out


func test_a_start_drags_the_flesh_behind_then_past_the_bone_then_rests() -> void:
	var spring := PoseSpring.new()
	spring.kick(Vector3.RIGHT)
	var path := _swing(spring, 300)
	assert_float(path[3]).is_less(0.0)
	var highest := 0.0
	for x in path:
		highest = maxf(highest, x)
	assert_float(highest).is_greater(0.01)
	assert_float(absf(path[-1])).is_less(0.001)


func test_the_swing_is_the_same_at_any_frame_rate() -> void:
	var slow := PoseSpring.new()
	var fast := PoseSpring.new()
	slow.kick(Vector3.RIGHT)
	fast.kick(Vector3.RIGHT)
	_swing(slow, 15, 1.0 / 30.0)
	_swing(fast, 60, 1.0 / 120.0)
	assert_float(slow.offset.x).is_equal_approx(fast.offset.x, 0.0001)


func test_the_flesh_never_leaves_the_body() -> void:
	var spring := PoseSpring.new()
	spring.kick(Vector3.RIGHT * 100.0)
	spring.step(STEP, FREQUENCY, DAMPING)
	spring.limit(0.1)
	assert_float(spring.offset.length()).is_less_equal(0.1001)
