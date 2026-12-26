extends GdUnitTestSuite
## The sun turns every frame and the texels of its shadows stay where they are around the player.

const NEAR := 0.05
const REACH := 190.0
const SPREAD := 1.2
## Degrees that the sun covers in a frame, with a day of 24 minutes at 60 frames per second.
const TURN := 0.0042


func test_the_texel_of_the_last_cascade_is_a_multiple_of_the_others() -> void:
	var shares := SteadySun.splits(NEAR, REACH, SPREAD)
	var ends: Array[float] = [NEAR]
	for share in shares:
		ends.append(NEAR + share * (REACH - NEAR))
	ends.append(REACH)
	var radii: Array[float] = []
	for i in 4:
		radii.append(Vector2(ends[i + 1] * SPREAD, (ends[i + 1] - ends[i]) * 0.5).length())

	for i in 4:
		assert_float(radii[i] / radii[3]).is_equal_approx(SteadySun.REACH[i], 0.0001)


func test_the_near_grid_moves_by_whole_texels_over_the_player() -> void:
	var texel := SteadySun.texel_width(NEAR, REACH, SPREAD, 4096)
	for spot: Vector3 in [Vector3(-300.0, 10.0, 250.0), Vector3(-12.0, 8.0, 47.0)]:
		var sun := Basis.looking_at(-_toward(0), Vector3.UP)
		var worst_slip := 0.0
		var worst_turn := 0.0
		var worst_aim := 0.0
		for frame in range(1, 600):
			var next := SteadySun.turned(sun, _toward(frame), spot, texel)
			for axis in 2:
				var moved := (
					(next[axis].dot(spot) - sun[axis].dot(spot)) / (texel * SteadySun.REACH[0])
				)
				worst_slip = maxf(worst_slip, absf(moved - roundf(moved)))
			worst_turn = maxf(worst_turn, next.z.angle_to(sun.z))
			worst_aim = maxf(worst_aim, next.z.angle_to(_toward(frame)))
			sun = next

		assert_float(worst_slip).is_less(0.1)
		# A roof ten metres up moves its shadow by less than a centimetre and a half.
		assert_float(worst_turn).is_less(0.0015)
		assert_float(worst_aim).is_less(0.0015)
		assert_float(sun.determinant()).is_equal_approx(1.0, 0.0001)


func test_near_the_origin_the_sun_points_exactly_where_it_is_asked() -> void:
	var before := Basis.looking_at(-_toward(0), Vector3.UP)
	var next := SteadySun.turned(before, _toward(1), Vector3(5.0, 2.0, 5.0), 0.2)

	assert_vector(next.z).is_equal_approx(_toward(1), Vector3.ONE * 0.00001)


func test_a_jump_of_the_clock_starts_the_grid_afresh() -> void:
	var before := Basis.looking_at(-_toward(0), Vector3.UP)
	var next := SteadySun.turned(before, _toward(5000), Vector3(-300.0, 10.0, 250.0), 0.2)

	assert_vector(next.z).is_equal_approx(_toward(5000), Vector3.ONE * 0.00001)


## Direction toward the sun after some frames of a morning.
func _toward(frame: int) -> Vector3:
	var climb := deg_to_rad(35.0 + frame * TURN * 0.6)
	var side := deg_to_rad(20.0 + frame * TURN)
	return Vector3(cos(side) * cos(climb), sin(climb), sin(side) * cos(climb))
