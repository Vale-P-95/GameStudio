## The water that falls in the harbour: every piece of the model has its material and no shadow.
extends GdUnitTestSuite

const FALLS := preload("res://assets/art/environments/narrows_riva/acqua_cadente.glb")


func test_every_piece_of_falling_water_is_dressed_and_throws_no_shadow() -> void:
	var falls := TideCorner.new()
	falls.model = FALLS
	add_child(falls)
	auto_free(falls)
	var pieces := falls.find_children("*", "MeshInstance3D", true, false)
	assert_int(pieces.size()).is_equal(15)
	for drawn: MeshInstance3D in pieces:
		assert_object(drawn.get_surface_override_material(0)).is_not_null()
		assert_int(drawn.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)


func test_what_is_left_out_is_not_drawn() -> void:
	var falls := TideCorner.new()
	falls.model = FALLS
	falls.leaves = PackedStringArray(["getto_scolo"])
	add_child(falls)
	auto_free(falls)
	assert_object(falls.find_child("getto_scolo", true, false)).is_null()
	assert_object(falls.find_child("getto_gronda", true, false)).is_not_null()
