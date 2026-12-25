extends GdUnitTestSuite
## CrownField and what stands around it: a tree wears it only while LightInMatter is on, no light
## is made from nothing, and the sky shared out among four pieces is still the ambient.

const MODEL := "tree_oak_a"
const SHARED := "res://assets/art/shaders/crown_light.gdshaderinc"
const LEAVES := "res://assets/art/shaders/crown_leaves.gdshader"
const TODAY := "res://assets/art/shaders/storybook_leaves.gdshader"

var _was_on := false


func before_test() -> void:
	_was_on = LightInMatter.is_on()


func after_test() -> void:
	LightInMatter.use(_was_on)


func _leaves_of(mesh: Mesh) -> ShaderMaterial:
	for i in mesh.get_surface_count():
		var paint := mesh.surface_get_material(i) as ShaderMaterial
		if paint.get_shader_parameter("leaves_tex") != null:
			return paint
	return null


func test_off_gives_the_leaves_and_the_mesh_of_today() -> void:
	LightInMatter.use(true)
	var lit := TreeLibrary.mesh(MODEL, "oak")
	LightInMatter.use(false)
	var plain := TreeLibrary.mesh(MODEL, "oak")
	assert_str(_leaves_of(plain).shader.resource_path).is_equal(TODAY)
	assert_object(_leaves_of(plain)).is_same(TreeLibrary.material("leaves", "oak"))
	assert_str(_leaves_of(lit).shader.resource_path).is_equal(LEAVES)
	assert_int(lit.get_faces().size()).is_equal(plain.get_faces().size())


func test_a_plant_without_a_field_keeps_its_look() -> void:
	LightInMatter.use(true)
	assert_object(CrownField.of("tree_iris_a")).is_null()
	var iris := TreeLibrary.mesh("tree_iris_a", "stillmere_flora")
	assert_str(_leaves_of(iris).shader.resource_path).is_equal(TODAY)


func test_the_look_of_the_species_goes_along() -> void:
	LightInMatter.use(true)
	var paint := _leaves_of(TreeLibrary.mesh("tree_alder_a", "alder"))
	for value: String in TreeLibrary.LEAF_LOOK["alder"]:
		assert_that(paint.get_shader_parameter(value)).is_equal(
			TreeLibrary.LEAF_LOOK["alder"][value]
		)


func test_every_baked_field_is_whole() -> void:
	var count := 0
	for file in DirAccess.get_files_at(CrownField.DIR):
		if file.get_extension() != "tres":
			continue
		count += 1
		var field := CrownField.of(file.get_basename())
		assert_object(field).override_failure_message(file).is_not_null()
		assert_int(field.paints.size()).is_equal(field.passing.size())
		assert_float(field.sky_gain).is_between(1.0, 6.0)
		assert_float(field.openness).is_between(0.7, 1.0)
	assert_int(count).is_greater_equal(20)


func test_a_torn_field_is_refused() -> void:
	var torn := CrownField.new()
	torn.cells = Vector3i(2, 2, 2)
	torn.data = PackedByteArray([1, 2, 3])
	assert_bool(torn.is_whole()).is_false()


func test_light_crosses_less_crown_going_out_than_going_in() -> void:
	var field := CrownField.of(MODEL)
	var size := Vector3(field.cells) * field.cell
	var middle := field.low + size * 0.5
	var west := middle - Vector3(size.x * 0.4, 0.0, 0.0)
	assert_float(field.depth(west, Vector3.LEFT)).is_less(field.depth(west, Vector3.RIGHT))
	assert_float(field.depth(middle, Vector3.UP)).is_greater(0.0)


## The mean of the beam over a round clump is the share of the sun that gets there: the caps move
## the light about and never add any. Same formula as crown_beam.
func test_the_caps_of_a_clump_carry_the_share_of_the_sun() -> void:
	assert_str(FileAccess.get_file_as_string(SHARED)).contains(
		"clamp((share - (0.5 - 0.49 * facing)) / soft + 0.5, -1.0, 2.0)"
	)
	for share: float in [0.0, 0.05, 0.3, 0.5, 0.8, 1.0]:
		var soft := clampf(2.0 * minf(share, 1.0 - share), 0.02, 0.6)
		var sum := 0.0
		for i in 1000:
			var facing := (i + 0.5) / 500.0 - 1.0
			sum += clampf((share - (0.5 - 0.49 * facing)) / soft + 0.5, 0.0, 1.0)
		assert_float(sum / 1000.0).is_equal_approx(share, 0.012)


func test_the_pieces_of_sky_add_up_to_the_ambient() -> void:
	var ambient := Vector3(0.31, 0.22, 0.24)
	var pieces := DayNightCycle.sky_pieces(
		ambient,
		Vector3(0.09, 0.12, 0.34),
		Vector3(1.0, 0.31, 0.06),
		Vector3(0.4, 0.2, 0.05),
		0.2,
		DayNightCycle.GROUND_LIGHT
	)
	var mean := Vector3.ZERO
	for i in 4:
		mean += pieces[i] * DayNightCycle.SKY_SHARE[i]
	assert_vector(mean).is_equal_approx(ambient, Vector3.ONE * 1e-4)
	assert_vector(pieces[1]).is_not_equal(pieces[2])


func test_a_black_sky_gives_no_light() -> void:
	var none := Vector3.ZERO
	for piece in DayNightCycle.sky_pieces(none, none, none, none, 0.0, none):
		assert_bool(piece.is_finite()).is_true()
		assert_vector(piece).is_equal(none)


func test_the_shader_and_the_code_share_their_constants() -> void:
	var text := FileAccess.get_file_as_string(SHARED)
	assert_str(text).contains("CROWN_RANGE = %.1f;" % CrownField.RANGE)
	assert_str(text).contains("CROWN_SKY_SHARE = vec4(0.30, 0.20, 0.20, 0.30)")
	assert_vector(DayNightCycle.SKY_SHARE).is_equal(Vector4(0.30, 0.20, 0.20, 0.30))


## Leaves and bark share one node: the values of an instance keep the places of storybook_leaves.
func test_the_tint_and_the_fade_keep_their_places() -> void:
	var text := FileAccess.get_file_as_string(LEAVES)
	assert_str(text).contains("vec3 leaf_tint : source_color, instance_index(9)")
	assert_str(text).contains("far_shown(")
	assert_str(text).contains("INSTANCE_CUSTOM.a > 0.5 ? INSTANCE_CUSTOM.rgb : leaf_tint")
