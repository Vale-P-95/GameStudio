extends GdUnitTestSuite
## Shapes of Ḫumbaba's ground dangers (design/mechanics/incontri-cedar-deep.md
## section 6, "Mosse"): local points have +y forward.


func test_a_disc_covers_up_to_its_radius() -> void:
	var disc := HumbabaHazard.Shape.DISC
	assert_bool(HumbabaHazard.shape_covers(disc, Vector2(2.4, 0.0), 2.5, 0.0, 0.0)).is_true()
	assert_bool(HumbabaHazard.shape_covers(disc, Vector2(0.0, -2.6), 2.5, 0.0, 0.0)).is_false()


func test_a_strip_runs_forward_only_and_within_its_width() -> void:
	var strip := HumbabaHazard.Shape.STRIP
	assert_bool(HumbabaHazard.shape_covers(strip, Vector2(1.0, 20.0), 24.0, 2.5, 0.0)).is_true()
	assert_bool(HumbabaHazard.shape_covers(strip, Vector2(1.5, 20.0), 24.0, 2.5, 0.0)).is_false()
	assert_bool(HumbabaHazard.shape_covers(strip, Vector2(0.0, -1.0), 24.0, 2.5, 0.0)).is_false()
	assert_bool(HumbabaHazard.shape_covers(strip, Vector2(0.0, 25.0), 24.0, 2.5, 0.0)).is_false()


func test_a_cone_covers_half_its_angle_each_side_within_reach() -> void:
	var cone := HumbabaHazard.Shape.CONE
	var inside := Vector2(sin(deg_to_rad(28.0)), cos(deg_to_rad(28.0))) * 10.0
	var outside := Vector2(sin(deg_to_rad(32.0)), cos(deg_to_rad(32.0))) * 10.0
	assert_bool(HumbabaHazard.shape_covers(cone, inside, 16.0, 0.0, 60.0)).is_true()
	assert_bool(HumbabaHazard.shape_covers(cone, outside, 16.0, 0.0, 60.0)).is_false()
	assert_bool(HumbabaHazard.shape_covers(cone, Vector2(0.0, 17.0), 16.0, 0.0, 60.0)).is_false()
	assert_bool(HumbabaHazard.shape_covers(cone, Vector2(0.0, -3.0), 16.0, 0.0, 60.0)).is_false()
