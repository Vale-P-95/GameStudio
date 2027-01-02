extends GdUnitTestSuite
## The length of the camera (CameraArm) against walls, corners and posts: it comes in before a wall
## arrives, never stands in one, and leaves thin things alone.

const FRAME := 1.0 / 60.0
const WANTED := 5.0
const HOLD := Vector3(0.0, 1.5, 0.0)
## Change of the step in one frame, as a share of the distance, that is seen as a jump.
const JUMP := 0.12

var _place: Node3D
var _arm: CameraArm


func before_test() -> void:
	_place = auto_free(Node3D.new())
	add_child(_place)
	_arm = CameraArm.new()


func _add_box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	body.position = at
	_place.add_child(body)


## Two ticks, so the space knows the new bodies.
func _space() -> PhysicsDirectSpaceState3D:
	await PhysicsTicks.run(self, 2)
	return _place.get_world_3d().direct_space_state


## Plays the arm frame by frame. `at` gives {hold, look} for a time. Returns the biggest jump
## (share of the distance) and the shortest length.
func _play(space: PhysicsDirectSpaceState3D, seconds: float, at: Callable) -> Dictionary:
	var first: Dictionary = at.call(0.0)
	_arm.reset(space, first["hold"], first["look"], WANTED)
	var before := _arm.length
	var step_before := 0.0
	var worst := 0.0
	var shortest := before
	for i in range(1, int(seconds / FRAME)):
		var now: Dictionary = at.call(i * FRAME)
		var length := _arm.step(space, now["hold"], now["look"], WANTED, FRAME)
		var step := length - before
		worst = maxf(worst, absf(step - step_before) / minf(length, before))
		shortest = minf(shortest, length)
		var solid := _arm.free_length(space, now["hold"], now["look"], WANTED, true)
		assert_float(length).is_less_equal(solid + 0.001)
		before = length
		step_before = step
	return {"jump": worst, "shortest": shortest}


func test_nothing_in_the_way_leaves_the_full_length() -> void:
	var space := await _space()
	_arm.reset(space, HOLD, Vector2(-0.2, 0.0), WANTED)
	assert_float(_arm.step(space, HOLD, Vector2(-0.2, 0.0), WANTED, FRAME)).is_equal(WANTED)


func test_turning_toward_a_wall_comes_in_without_a_jump() -> void:
	# A wall on the right, 2 m away, that begins beside her and runs behind.
	_add_box(Vector3(2.5, 2.0, 5.0), Vector3(1.0, 4.0, 10.0))
	var space := await _space()
	var seen := await _play(
		space,
		1.6,
		func(time: float) -> Dictionary:
			return {"hold": HOLD, "look": Vector2(-0.1, smoothstep(0.0, 1.6, time) * PI * 0.5)}
	)
	assert_float(seen["jump"]).is_less(JUMP)
	assert_float(seen["shortest"]).is_less(2.0)


func test_running_past_a_corner_comes_in_without_a_jump() -> void:
	# She runs along x; behind the camera line a house begins, 1.5 m behind her.
	_add_box(Vector3(9.0, 2.0, 4.5), Vector3(8.0, 4.0, 6.0))
	var space := await _space()
	var seen := await _play(
		space,
		1.6,
		func(time: float) -> Dictionary:
			return {"hold": HOLD + Vector3(time * 5.0, 0.0, 0.0), "look": Vector2(-0.1, 0.0)}
	)
	assert_float(seen["jump"]).is_less(JUMP)
	assert_float(seen["shortest"]).is_less(1.6)


func test_a_post_passes_without_moving_the_camera() -> void:
	_add_box(Vector3(3.0, 1.5, 2.0), Vector3(0.25, 3.0, 0.25))
	var space := await _space()
	var seen := await _play(
		space,
		1.2,
		func(time: float) -> Dictionary:
			return {"hold": HOLD + Vector3(time * 5.0, 0.0, 0.0), "look": Vector2(-0.1, 0.0)}
	)
	assert_float(seen["shortest"]).is_greater(WANTED - 0.3)


func test_a_post_that_stays_before_her_brings_the_camera_in_front_of_it() -> void:
	_add_box(Vector3(0.0, 1.5, 2.5), Vector3(0.4, 3.0, 0.4))
	var space := await _space()
	_arm.reset(space, HOLD, Vector2.ZERO, WANTED)
	for i in 90:
		_arm.step(space, HOLD, Vector2.ZERO, WANTED, FRAME)
	assert_float(_arm.length).is_between(1.5, 2.3)


func test_a_post_at_her_back_leaves_the_lens_behind_it() -> void:
	_add_box(Vector3(0.0, 1.5, 0.7), Vector3(0.12, 3.0, 0.12))
	var space := await _space()
	_arm.reset(space, HOLD, Vector2.ZERO, WANTED)
	for i in 90:
		_arm.step(space, HOLD, Vector2.ZERO, WANTED, FRAME)
	assert_float(_arm.length).is_greater(WANTED - 0.1)


## Two poles and two rails as wide as a wall, like the racks of the drying fish.
func test_a_rack_at_her_back_is_not_a_wall() -> void:
	for side: float in [-1.8, 1.8]:
		_add_box(Vector3(side, 0.95, 0.6), Vector3(0.12, 1.9, 0.12))
	for height: float in [0.94, 1.56]:
		_add_box(Vector3(0.0, height, 0.6), Vector3(3.72, 0.07, 0.08))
	var space := await _space()
	for aside: float in [0.0, 1.0, 1.7]:
		var hold := HOLD + Vector3.RIGHT * aside
		_arm.reset(space, hold, Vector2.ZERO, WANTED)
		assert_float(_arm.length).is_greater(WANTED - 0.1)


func test_a_low_wall_is_not_a_rail() -> void:
	_add_box(Vector3(0.0, 0.85, 0.8), Vector3(6.0, 1.7, 0.2))
	var space := await _space()
	assert_float(_arm.free_length(space, HOLD, Vector2.ZERO, WANTED, true)).is_less(0.8)


func test_a_wall_is_never_taken_for_a_post() -> void:
	_add_box(Vector3(0.0, 1.5, 3.0), Vector3(3.0, 3.0, 0.2))
	var space := await _space()
	assert_float(_arm.free_length(space, HOLD, Vector2.ZERO, WANTED, true)).is_less(2.9)


func test_the_way_out_is_slow_and_does_not_overshoot() -> void:
	var space := await _space()
	_arm.reset(space, HOLD, Vector2.ZERO, 1.0)
	var before := _arm.length
	for i in 180:
		var length := _arm.step(space, HOLD, Vector2.ZERO, WANTED, FRAME)
		assert_float(length - before).is_less_equal(CameraArm.OUT_SPEED * FRAME + 0.001)
		assert_float(length).is_less_equal(WANTED)
		before = length
	assert_float(before).is_greater(WANTED - 0.05)


func test_the_same_way_out_at_any_frame_rate() -> void:
	var space := await _space()
	var lengths: Array[float] = []
	for rate: int in [30, 144]:
		_arm = CameraArm.new()
		_arm.reset(space, HOLD, Vector2.ZERO, 2.0)
		for i in rate / 2:
			_arm.step(space, HOLD, Vector2.ZERO, WANTED, 1.0 / rate)
		lengths.append(_arm.length)
	assert_float(lengths[0]).is_equal_approx(lengths[1], 0.1)


func test_a_post_before_a_wall_leaves_the_room_up_to_the_wall() -> void:
	_add_box(Vector3(0.0, 1.5, 1.5), Vector3(0.2, 3.0, 0.2))
	_add_box(Vector3(0.0, 2.0, 4.5), Vector3(20.0, 4.0, 1.0))
	var space := await _space()
	var free := _arm.free_length(space, HOLD, Vector2.ZERO, WANTED, true)
	assert_float(free).is_between(3.6, 4.0)


## Walks from in front of a door in a wall to deep in the room behind it, looking ahead.
func _through_a_door(follows: bool) -> Dictionary:
	_arm.through_doors = follows
	for side: float in [-1.0, 1.0]:
		_add_box(Vector3(side * 3.6, 2.0, 0.0), Vector3(6.0, 4.0, 0.5))
	var space := await _space()
	return await _play(
		space,
		2.0,
		func(time: float) -> Dictionary:
			return {"hold": Vector3(0.0, 1.5, maxf(2.0 - time * 4.5, -2.5)), "look": Vector2.ZERO}
	)


func test_the_lens_comes_in_through_the_door_after_her() -> void:
	var seen := await _through_a_door(true)
	assert_float(seen["jump"]).is_less(JUMP)
	# She stops 2.5 m past the middle of the wall: the lens stands on her side of it.
	assert_float(_arm.length).is_less(2.4)
	assert_float(seen["shortest"]).is_greater(CameraArm.DOOR_ROOM)


func test_without_following_the_lens_waits_outside_the_door() -> void:
	await _through_a_door(false)
	assert_float(_arm.length).is_equal_approx(WANTED, 0.01)


func test_the_walls_of_a_lane_are_not_a_door() -> void:
	_arm.through_doors = true
	for side: float in [-1.0, 1.0]:
		_add_box(Vector3(side * 1.6, 2.0, 0.0), Vector3(1.0, 4.0, 30.0))
	var space := await _space()
	_arm.reset(space, HOLD, Vector2.ZERO, WANTED)
	for i in 30:
		_arm.step(space, HOLD, Vector2.ZERO, WANTED, FRAME)
	assert_float(_arm.length).is_equal_approx(WANTED, 0.01)
