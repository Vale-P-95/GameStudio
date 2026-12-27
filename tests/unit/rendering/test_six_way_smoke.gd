## The parts of the six-way smoke that need no graphics card: the sheets, the card, the recipes.
extends GdUnitTestSuite

const SHEETS: Array[String] = [
	"res://assets/art/textures/vfx/six_way_smoke_a.png",
	"res://assets/art/textures/vfx/six_way_smoke_b.png",
]
const MOMENTS := 64
## Channels of the sheets.
const RIGHT := 0
const UP := 1


func test_the_sheets_are_stacks_of_moments() -> void:
	for sheet: Texture3D in [SixWaySmoke.SHEET_A, SixWaySmoke.SHEET_B]:
		assert_int(sheet.get_depth()).is_equal(MOMENTS)
		assert_int(sheet.get_width()).is_equal(sheet.get_height())
		assert_bool(sheet.has_mipmaps()).is_true()


func test_nothing_touches_the_border_of_a_moment() -> void:
	var sheet := _sheet(0)
	var cell := sheet.get_width() / 8
	var worst := 0.0
	for i in sheet.get_width():
		for line in 8:
			worst = maxf(worst, sheet.get_pixel(i, line * cell).a)
			worst = maxf(worst, sheet.get_pixel(line * cell, i).a)
	assert_float(worst).is_less(0.01)


func test_each_light_brightens_its_own_side() -> void:
	var plus := _sheet(0)
	var minus := _sheet(1)
	for moment: int in [0, 20, 40]:
		assert_float(_lean(plus, plus, moment, RIGHT).x).is_greater(0.0)
		assert_float(_lean(minus, plus, moment, RIGHT).x).is_less(0.0)
		# Rows grow downward.
		assert_float(_lean(plus, plus, moment, UP).y).is_less(0.0)
		assert_float(_lean(minus, plus, moment, UP).y).is_greater(0.0)


func test_the_card_holds_the_circle_of_the_sheet_with_less_area_than_a_square() -> void:
	var arrays := SixWaySmoke._card().surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var area := 0.0
	for i in points.size():
		var next := points[(i + 1) % points.size()]
		area += points[i].cross(next).z * 0.5
		assert_float(((points[i] + next) * 0.5).length()).is_equal_approx(0.5, 0.0001)
		assert_vector(uvs[i]).is_equal_approx(
			Vector2(points[i].x + 0.5, 0.5 - points[i].y), Vector2.ONE * 0.0001
		)
	assert_float(area).is_equal_approx(0.8284, 0.001)


func test_the_material_carries_the_exported_values() -> void:
	var smoke: SixWaySmoke = auto_free(SixWaySmoke.campfire())
	smoke.density = 0.31
	var paint := smoke.look()
	var known := SixWaySmoke.SHADER.get_shader_uniform_list().map(
		func(one: Dictionary) -> String: return one["name"]
	)
	assert_float(paint.get_shader_parameter("density")).is_equal(0.31)
	assert_float(paint.get_shader_parameter("life_time")).is_equal(smoke.life)
	for key: String in ["sheet_a", "sheet_b", "moments", "fades", "through", "near_fade", "curl"]:
		assert_array(known).contains([key])
		assert_bool(paint.get_shader_parameter(key) == null).is_false()


func test_a_chimney_runs_on_and_a_blow_ends() -> void:
	var chimney: SixWaySmoke = auto_free(SixWaySmoke.chimney(0.5))
	add_child(chimney)
	assert_bool(chimney.one_shot).is_false()
	assert_float(chimney.preprocess).is_equal(chimney.life)
	assert_int(chimney.amount).is_equal(ChimneySmoke.PUFFS)
	var dust := SixWaySmoke.heavy_blow(1.0).burst(self, Vector3(1, 2, 3))
	assert_bool(dust.one_shot).is_true()
	assert_vector(dust.global_position).is_equal(Vector3(1, 2, 3))
	dust.finished.emit()
	assert_bool(dust.is_queued_for_deletion()).is_true()


func test_the_box_holds_the_smoke_in_a_storm() -> void:
	var smoke: SixWaySmoke = auto_free(SixWaySmoke.chimney())
	var box := smoke.reach()
	var blown := smoke.wind_carry * 3.0 * smoke.life
	assert_bool(box.has_point(Vector3(blown, smoke.speed.y * smoke.life, 0.0))).is_true()
	assert_bool(box.has_point(Vector3(0.0, -smoke.depth, -blown))).is_true()


static func _sheet(which: int) -> Image:
	var picture := Image.load_from_file(ProjectSettings.globalize_path(SHEETS[which]))
	picture.convert(Image.FORMAT_RGBA8)
	return picture


## Where the light of `channel` lies in a moment, from its middle of opacity (pixels).
static func _lean(light: Image, cover: Image, moment: int, channel: int) -> Vector2:
	var cell := light.get_width() / 8
	var corner := Vector2i(moment % 8, moment / 8) * cell
	var lit := Vector2.ZERO
	var lit_sum := 0.0
	var body := Vector2.ZERO
	var body_sum := 0.0
	for y in range(0, cell, 2):
		for x in range(0, cell, 2):
			var at := corner + Vector2i(x, y)
			var alpha := cover.get_pixelv(at).a
			var glow: float = light.get_pixelv(at)[channel] * alpha
			body += Vector2(x, y) * alpha
			body_sum += alpha
			lit += Vector2(x, y) * glow
			lit_sum += glow
	return lit / lit_sum - body / body_sum
