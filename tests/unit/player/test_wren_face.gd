extends GdUnitTestSuite

const Face := preload("res://src/gameplay/player/wren_face.gd")


func test_a_blink_shuts_holds_and_opens() -> void:
	assert_float(Face.blink_at(-0.1)).is_equal(0.0)
	assert_float(Face.blink_at(0.0)).is_equal(0.0)
	assert_float(Face.blink_at(Face.CLOSE + Face.HOLD * 0.5)).is_equal(1.0)
	assert_float(Face.blink_at(Face.CLOSE + Face.HOLD + Face.OPEN)).is_equal(0.0)


func test_each_surface_gets_its_shader_by_name() -> void:
	assert_object(WrenLook.shader_for("M_WrenCold_Skin_Head")).is_same(WrenLook.SKIN)
	assert_object(WrenLook.shader_for("M_WrenCold_Eyes_Head")).is_same(WrenLook.EYE)
	assert_object(WrenLook.shader_for("M_WrenCold_Face_Head")).is_same(WrenLook.HAIR)
	assert_object(WrenLook.shader_for("M_WrenCold_Locks_Hair")).is_same(WrenLook.HAIR)
	assert_object(WrenLook.shader_for("M_WrenCold_Head")).is_same(WrenLook.BODY)
	assert_object(WrenLook.shader_for("M_WrenDefault_Skirt")).is_same(WrenLook.BODY)
