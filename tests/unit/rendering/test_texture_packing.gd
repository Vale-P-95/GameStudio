extends GdUnitTestSuite
## The step that compresses the pictures of the models (E-134) must know the settings Godot
## writes for them.

const Pack := preload("res://tools/godot/memory_lens/pack_textures.gd")
const WRITTEN := """[params]

compress/mode=0
compress/high_quality=false
compress/normal_map=0
"""


func test_turns_an_uncompressed_picture_into_bc7() -> void:
	var packed := Pack.turned(WRITTEN, Pack.PLAIN, Pack.PACKED)
	assert_str(packed).contains("compress/mode=2")
	assert_str(packed).contains("compress/high_quality=true")


func test_leaves_an_already_packed_picture_alone() -> void:
	var packed := Pack.turned(WRITTEN, Pack.PLAIN, Pack.PACKED)
	assert_str(Pack.turned(packed, Pack.PLAIN, Pack.PACKED)).is_equal(packed)
