## The colour grade of a land (LandGrade): what it moves and, above all, what it leaves alone.
extends GdUnitTestSuite

const NOTHING := {}
const PLATES := {
	"contrast": 0.3,
	"depth": 0.3,
	"pivot": 0.6,
	"umber": 0.8,
	"shadow": [0.01, 0.02],
	"light": [0.0, 0.01],
	"saturation": 1.05,
	"sea_sky": 1.2,
}


func test_an_empty_grade_leaves_every_colour_where_it_is() -> void:
	for colour: Color in [Color.BLACK, Color.WHITE, Color("#4A3F6A"), Color("#35A0A8")]:
		var out := LandGrade.graded(colour, NOTHING)
		assert_float(out.r).is_equal_approx(colour.r, 0.005)
		assert_float(out.g).is_equal_approx(colour.g, 0.005)
		assert_float(out.b).is_equal_approx(colour.b, 0.005)


func test_black_and_white_hold_under_a_full_grade() -> void:
	var black := LandGrade.graded(Color.BLACK, PLATES)
	var white := LandGrade.graded(Color.WHITE, PLATES)
	assert_float(black.get_luminance()).is_less(0.01)
	assert_float(white.r).is_greater(0.98)
	assert_float(white.b).is_greater(0.96)


func test_violet_shadow_becomes_umber() -> void:
	var out := LandGrade.graded(Color("#4A3F6A"), PLATES)
	assert_float(out.r).is_greater(out.b)


func test_violet_flower_keeps_its_violet() -> void:
	var out := LandGrade.graded(Color("#A050D8"), PLATES)
	assert_float(out.b).is_greater(out.r)
	assert_float(out.r).is_greater(out.g)


func test_leaf_brings_grass_to_olive_and_leaves_the_rest() -> void:
	var spec := {"leaf": [0.8, 0.2]}
	var grass := LandGrade.to_oklab(Color("#7CB030"))
	var out := LandGrade.to_oklab(LandGrade.graded(Color("#7CB030"), spec))
	assert_float(out.y).is_greater(grass.y + 0.01)
	assert_float(Vector2(out.y, out.z).length()).is_less(Vector2(grass.y, grass.z).length())
	for colour: Color in [Color("#C8402C"), Color("#8A6A48"), Color("#4A90D8"), Color("#35A0A8")]:
		var same := LandGrade.graded(colour, spec)
		assert_float(same.r).is_equal_approx(colour.r, 0.02)
		assert_float(same.g).is_equal_approx(colour.g, 0.02)
		assert_float(same.b).is_equal_approx(colour.b, 0.02)


func test_contrast_deepens_under_the_pivot_and_lifts_over_it() -> void:
	assert_float(LandGrade.curve(0.3, 0.3, 0.3, 0.6)).is_less(0.3)
	assert_float(LandGrade.curve(0.8, 0.3, 0.3, 0.6)).is_greater(0.8)
	assert_float(LandGrade.curve(0.6, 0.3, 0.3, 0.6)).is_equal_approx(0.6, 0.0001)


func test_greys_never_cross_so_no_gradient_turns_back() -> void:
	var before := -1.0
	for i in 65:
		var light := LandGrade.graded(Color.from_hsv(0.0, 0.0, i / 64.0), PLATES).get_luminance()
		assert_float(light).is_greater_equal(before)
		before = light


func test_by_night_the_environment_carries_no_grade() -> void:
	var env := Environment.new()
	var grade := LandGrade.new(PLATES)
	grade.apply(env, 1.0)
	assert_bool(env.adjustment_enabled).is_true()
	assert_object(env.adjustment_color_correction).is_not_null()
	grade.apply(env, 0.0)
	assert_bool(env.adjustment_enabled).is_false()


func test_the_table_reads_back_the_colour_that_went_in() -> void:
	# The tonemapper reads from edge to edge: the first tries were 8 levels too dark and too light.
	var slices := LandGrade.table_slices(LandGrade.graded_slices(NOTHING), 1.0)
	for level: float in [0.05, 0.25, 0.5, 0.75, 0.95]:
		var at := level * LandGrade.SIDE - 0.5
		var low := slices[0].get_pixel(floori(at), 0).r
		var high := slices[0].get_pixel(floori(at) + 1, 0).r
		assert_float(lerpf(low, high, fposmod(at, 1.0))).is_equal_approx(level, 0.004)


func test_the_table_keeps_pure_black_and_pure_white() -> void:
	var slices := LandGrade.table_slices(LandGrade.graded_slices(NOTHING), 1.0)
	var last := LandGrade.SIDE - 1
	assert_that(slices[0].get_pixel(0, 0)).is_equal(Color.BLACK)
	assert_that(slices[last].get_pixel(last, last)).is_equal(Color.WHITE)
