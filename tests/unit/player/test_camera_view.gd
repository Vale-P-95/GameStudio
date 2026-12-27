extends GdUnitTestSuite
## CameraView: what the camera does behind Wren by speed and room, and that she stays in her place
## in the picture at every distance.

const FOLDER := "res://src/resources/player/camera_views/"
const ASPECT := 16.0 / 9.0


func _live() -> CameraView:
	return load(FOLDER + "view_live.tres")


## Where a point `side` to the left of the axis and `distance` ahead falls in the width.
func _place(side: float, distance: float, fov: float) -> float:
	return 0.5 - side / (2.0 * distance * tan(deg_to_rad(fov * 0.5)) * ASPECT)


func test_wren_keeps_her_place_however_near_the_camera_is() -> void:
	var view := _live()
	for distance: float in [1.0, 2.0, view.slow_distance]:
		var side := view.side_at(0.0, distance, ASPECT)
		assert_float(_place(side, distance, view.fov_at(0.0))).is_equal_approx(
			view.slow_place, 0.001
		)


func test_running_opens_the_view_and_no_further() -> void:
	var view := _live()
	assert_float(view.distance_at(0.0)).is_equal_approx(view.slow_distance, 0.001)
	assert_float(view.distance_at(view.fast_speed + 3.0)).is_equal_approx(view.fast_distance, 0.001)
	assert_float(view.fov_at(view.fast_speed)).is_equal_approx(view.fast_fov, 0.001)
	assert_float(view.distance_at(3.4)).is_between(view.slow_distance, view.fast_distance)


func test_a_narrow_passage_brings_it_nearer() -> void:
	var view := _live()
	var running := view.fast_speed
	assert_float(view.distance_at(running, view.narrow_room - 0.1)).is_equal_approx(
		view.narrow_distance, 0.001
	)
	(
		assert_float(view.distance_at(running, view.narrow_room * CameraView.NARROW_FADE))
		. is_equal_approx(view.fast_distance, 0.001)
	)


func test_todays_view_has_her_in_the_middle() -> void:
	var view: CameraView = load(FOLDER + "view_centred.tres")
	assert_float(view.side_at(6.0, 5.0, ASPECT)).is_equal_approx(0.0, 0.001)
