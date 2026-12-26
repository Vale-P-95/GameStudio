## LibraryRock: a painted stone takes the rock of the library its land asks for, and only then.
extends GdUnitTestSuite

const LANDS: Array[String] = [
	"cedar_deep", "eight_vales", "floe", "hollow_plains", "narrows", "scrivenhold", "stillmere"
]
const DRESSING := "res://src/levels/%s/data/%s_dressing.json"
const KIT := "res://assets/art/3d/environments/%s/%s_kit/%s_kit_%s"


func test_a_plain_stone_keeps_its_paint_alone() -> void:
	var paint := LandDressing.stone_material({"stone": "#808080"})
	assert_object(paint.get_shader_parameter("library_share")).is_null()


func test_a_stone_wears_the_rock_it_names() -> void:
	var paint := LandDressing.stone_material(
		{"stone": "#808080", "library": "vales_cliff", "library_metres": 1.5, "library_depth": 0}
	)
	assert_float(paint.get_shader_parameter("library_share")).is_equal(1.0)
	assert_float(paint.get_shader_parameter("library_metres")).is_equal(1.5)
	assert_object(paint.get_shader_parameter("library_albedo")).is_not_null()
	assert_object(paint.get_shader_parameter("library_normal")).is_not_null()
	assert_object(paint.get_shader_parameter("library_color")).is_null()


func test_every_rock_named_by_a_land_exists() -> void:
	for land in LANDS:
		var text := FileAccess.get_file_as_string(DRESSING % [land, land])
		var names := RegEx.create_from_string('"library": "([a-z_]+)"').search_all(text)
		assert_int(names.size()).override_failure_message(land).is_greater(0)
		for found in names:
			var drawing := LibraryRock.DIR + found.get_string(1)
			for kind: String in ["_albedo_height.webp", "_normal_rough.webp"]:
				assert_bool(ResourceLoader.exists(drawing + kind)).is_true()


func test_every_land_has_an_atlas_with_volume() -> void:
	for land in LANDS:
		for kind: String in ["albedo.png", "volume.webp"]:
			assert_bool(ResourceLoader.exists(KIT % [land, land, land, kind])).is_true()
