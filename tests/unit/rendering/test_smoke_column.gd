## The parts of the filmed smoke that need no graphics card: the films, the ribbon, the recipes.
extends GdUnitTestSuite

const SHEETS := "res://assets/art/textures/vfx/smoke_%s_%s.png"
const COLUMNS := 12
const ROWS := 8
## Each film with its moments a second.
const FILMS := [
	[SmokeColumn.FIRE, SmokeColumn.FIRE_RATE],
	[SmokeColumn.VENT, SmokeColumn.VENT_RATE],
]
## Seconds after which TIME starts again in Godot.
const ROLLOVER := 3600.0


func test_the_films_have_the_same_moments_and_fit_the_clock() -> void:
	for recipe: Array in FILMS:
		for sheet: TextureLayered in recipe[0]:
			assert_int(sheet.get_layers()).is_equal(COLUMNS * ROWS)
		# Or the smoke would jump once an hour.
		assert_float(fmod(ROLLOVER * recipe[1], COLUMNS * ROWS)).is_equal(0.0)


func test_the_smoke_is_a_veil_like_the_one_measured_in_the_videos() -> void:
	for title: String in ["fire", "vent"]:
		var film := _sheet(title, "a")
		var heaviest := 0
		var total := 0
		for y in range(0, film.get_height(), 7):
			for x in range(0, film.get_width(), 7):
				total += 1
				heaviest += int(film.get_pixel(x, y).a > 0.75)
		assert_float(float(heaviest) / total).is_less(0.01)


func test_the_last_moment_runs_into_the_first() -> void:
	for title: String in ["fire", "vent"]:
		var film := _sheet(title, "a")
		var usual := _change(film, 40, 41)
		assert_float(_change(film, COLUMNS * ROWS - 1, 0)).is_less(usual * 1.6)


func test_the_material_carries_the_exported_values() -> void:
	var smoke: SmokeColumn = auto_free(SmokeColumn.from_hood(1.02))
	smoke.density = 1.7
	var paint := smoke.look()
	var known := SmokeColumn.SHADER.get_shader_uniform_list().map(
		func(one: Dictionary) -> String: return one["name"]
	)
	assert_float(paint.get_shader_parameter("density")).is_equal(1.7)
	for key: String in [
		"sheet_a", "sheet_b", "sheet_m", "reach", "rate", "extent", "throat", "climb"
	]:
		assert_array(known).contains([key])
		assert_bool(paint.get_shader_parameter(key) == null).is_false()


func test_the_ribbon_faces_up_and_its_film_runs_down() -> void:
	var arrays := SmokeColumn._strip().surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	assert_int(points.size()).is_equal((SmokeColumn.STEPS + 1) * 2)
	for i in points.size():
		assert_vector(uvs[i]).is_equal_approx(
			Vector2(points[i].x + 0.5, 1.0 - points[i].y), Vector2.ONE * 0.0001
		)


func test_the_box_holds_the_smoke_in_a_storm() -> void:
	var smoke: SmokeColumn = auto_free(SmokeColumn.from_hood(1.02))
	var blown := smoke.wind_carry * SmokeColumn.STORM * smoke.extent.y / smoke.climb
	assert_bool(smoke.reach().has_point(Vector3(blown, smoke.extent.y, 0.0))).is_true()
	assert_bool(smoke.reach().has_point(Vector3(0.0, 0.0, -blown))).is_true()


static func _sheet(title: String, which: String) -> Image:
	return Image.load_from_file(ProjectSettings.globalize_path(SHEETS % [title, which]))


## Mean change of the opacity between two moments.
static func _change(film: Image, one: int, other: int) -> float:
	var cell := Vector2i(film.get_width() / COLUMNS, film.get_height() / ROWS)
	var from := Vector2i(one % COLUMNS, one / COLUMNS) * cell
	var to := Vector2i(other % COLUMNS, other / COLUMNS) * cell
	var total := 0.0
	var count := 0
	for y in range(0, cell.y, 5):
		for x in range(0, cell.x, 5):
			var spot := Vector2i(x, y)
			total += absf(film.get_pixelv(from + spot).a - film.get_pixelv(to + spot).a)
			count += 1
	return total / count
