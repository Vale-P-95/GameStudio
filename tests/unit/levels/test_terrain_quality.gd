## The patches that TerrainQuality writes into the shader of the terrain plugin.
extends GdUnitTestSuite

const STRUCT := "	// Struct to accumulate all texture data.\n"
const SHADER := (
	"void accumulate_material(const float weight, const vec2 texture_weight) {\n"
	+ "	vec3 i_vertex = v_vertex;\n\n	// Control map scale\n"
	+ "	if (blend < 1.0 \n			&& base) {\n	}\n"
	+ "	if (blend > 0.0 && texture_id[1] != texture_id[0]\n			&& over) {\n	}\n}\n"
	+ "void fragment() {\n	vec4 weights = vec4(1.0);\n"
	+ STRUCT
	+ "}\n"
)


func test_layers_that_cannot_show_are_not_read() -> void:
	var code := TerrainQuality.only_seen_layers(SHADER)
	var reach := "%.2f" % TerrainQuality.LAYER_REACH
	assert_str(code).contains("weights *= step(vec4(most - %s), weights);" % reach)
	assert_str(code).contains("	if (weight <= 0.0) {\n		return;\n	}\n	vec3 i_vertex")
	assert_str(code).contains("blend < 1.0 && texture_weight[0] > texture_weight[1] - %s\n" % reach)
	assert_str(code).contains("&& texture_weight[1] > texture_weight[0] - %s\n" % reach)


func test_the_corners_are_dropped_before_they_are_read() -> void:
	var code := TerrainQuality.only_seen_layers(SHADER)
	assert_int(code.find("weights *= step")).is_less(code.find(STRUCT))


## Four equal corners weigh 0.25 each: with a reach over that, one is always left.
func test_the_reach_never_empties_a_pixel() -> void:
	assert_float(TerrainQuality.LAYER_REACH).is_greater(0.5)


func test_a_changed_plugin_keeps_its_shader() -> void:
	var other := SHADER.replace("blend < 1.0", "blend <= 1.0")
	assert_str(TerrainQuality.only_seen_layers(other)).is_equal(other)
