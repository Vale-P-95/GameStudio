## Unit tests of the small kit pieces placed in scenes and thrown in the world
## (src/levels/kit/kit_piece.gd).
extends GdUnitTestSuite

const OUTLINE := 0.0015
const PIECES: Array[String] = ["camp_fire_base", "bait_laid", "snare_loop"]
const AMMO: Array[String] = ["river_stone", "clay_shot", "colour_ball"]


func test_a_piece_has_three_levels_that_follow_each_other() -> void:
	for piece in PIECES:
		var node: KitPiece = auto_free(KitPiece.create(piece, OUTLINE))
		add_child(node)
		assert_int(node.get_child_count()).is_equal(KitLibrary.LOD_SUFFIXES.size())
		var from := 0.0
		for part: MeshInstance3D in node.get_children():
			assert_object(part.mesh).is_not_null()
			assert_float(part.visibility_range_begin).is_equal(from)
			from = part.visibility_range_end


func test_every_kind_of_ammo_has_its_ball() -> void:
	for id in AMMO:
		assert_object(KitLibrary.mesh("sling_%s" % id, 0)).is_not_null()


func test_a_thin_outline_leaves_the_shared_mesh_as_it_was() -> void:
	var shared := KitLibrary.mesh("bait_laid", 0)
	var before := shared.surface_get_material(0)
	var node: KitPiece = auto_free(KitPiece.create("bait_laid", OUTLINE))
	add_child(node)
	assert_object(shared.surface_get_material(0)).is_same(before)
