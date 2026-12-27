extends GdUnitTestSuite
## A tree rebuilt by its generator loses the roots and the collars of its limbs: the step
## tools/blender/trees/root_feet.py has to run again on it.

const TREES := "res://assets/art/3d/environments/trees/tree_%s_LOD%d.glb"
const ROOTED: Array[String] = [
	"cedar_a",
	"cedar_b",
	"cedar_column_a",
	"cedar_column_b",
	"cedar_wide_a",
	"cedar_wide_b",
	"oak_a",
	"oak_great_a",
	"alder_tall_a",
	"willow_lantern_a",
	"thorn_a",
	"poplar_banner_a",
	"almond_blossom_a",
	"birch_catkin_a",
	"pine_frost_a",
	"linden_lantern_a",
	"persimmon_a",
	"maple_shadow_a",
]
const GLB_JSON := 20


func test_trees_keep_their_roots_at_every_distance() -> void:
	for model in ROOTED:
		for level in 3:
			var path := TREES % [model, level]
			var file := FileAccess.open(path, FileAccess.READ)
			if file == null:
				continue  # An exported build has no source model.
			var head := file.get_buffer(GLB_JSON)
			if head.slice(0, 4).get_string_from_ascii() != "glTF":
				continue  # Only the pointer of the large file is here.
			var text := file.get_buffer(head.decode_u32(12)).get_string_from_utf8()
			var asset: Dictionary = (JSON.parse_string(text) as Dictionary)["asset"]
			(
				assert_dict(asset.get("extras", {}) as Dictionary)
				. override_failure_message("%s has no roots: run root_feet.py" % path)
				. contains_keys(["root_feet"])
			)
