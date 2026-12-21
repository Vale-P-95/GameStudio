extends GdUnitTestSuite
## Quick-tool wheel, variant 4 "ruota a pennini" (piano animazioni e
## controlli di Wren, HUD scelto).


func _tool(id: StringName, kind: QuickToolData.Kind, charges: int) -> QuickToolData:
	var data := QuickToolData.new()
	data.id = id
	data.kind = kind
	data.charges_per_rest = charges
	return data


func test_slots_follow_the_dpad_up_right_down_left() -> void:
	assert_vector(ToolWheel.slot_offset(0, 10.0)).is_equal(Vector2(0, -10))
	assert_vector(ToolWheel.slot_offset(1, 10.0)).is_equal(Vector2(10, 0))
	assert_vector(ToolWheel.slot_offset(2, 10.0)).is_equal(Vector2(0, 10))
	assert_vector(ToolWheel.slot_offset(3, 10.0)).is_equal(Vector2(-10, 0))


func test_an_invalid_slot_sits_on_the_centre() -> void:
	assert_vector(ToolWheel.slot_offset(-1, 10.0)).is_equal(Vector2.ZERO)
	assert_vector(ToolWheel.slot_offset(4, 10.0)).is_equal(Vector2.ZERO)


func test_tally_marks_are_clamped() -> void:
	assert_int(ToolWheel.tally_count(3, 5)).is_equal(3)
	assert_int(ToolWheel.tally_count(9, 5)).is_equal(5)
	assert_int(ToolWheel.tally_count(-2, 5)).is_equal(0)
	assert_int(ToolWheel.tally_count(3, -1)).is_equal(0)


func test_wheel_fades_in_holds_and_fades_out() -> void:
	assert_float(ToolWheel.alpha_at(-0.1, 0.2, 2.0, 0.5)).is_equal(0.0)
	assert_float(ToolWheel.alpha_at(0.1, 0.2, 2.0, 0.5)).is_equal_approx(0.5, 0.001)
	assert_float(ToolWheel.alpha_at(1.0, 0.2, 2.0, 0.5)).is_equal(1.0)
	assert_float(ToolWheel.alpha_at(2.45, 0.2, 2.0, 0.5)).is_equal_approx(0.5, 0.001)
	assert_float(ToolWheel.alpha_at(3.0, 0.2, 2.0, 0.5)).is_equal(0.0)


func test_zero_fades_pop_in_and_out() -> void:
	assert_float(ToolWheel.alpha_at(0.0, 0.0, 2.0, 0.0)).is_equal(1.0)
	assert_float(ToolWheel.alpha_at(2.0, 0.0, 2.0, 0.0)).is_equal(0.0)


func test_every_quick_tool_has_a_glyph() -> void:
	for kind: QuickToolData.Kind in QuickToolData.Kind.values():
		var data := _tool(&"unknown", kind, 2)
		assert_array(ToolWheel.glyph_for(data)).is_not_empty()
	assert_array(ToolWheel.glyph_for(null)).is_empty()


func test_the_tool_id_picks_its_own_glyph() -> void:
	var data := _tool(&"cucumber", QuickToolData.Kind.BAIT, 2)
	assert_array(ToolWheel.glyph_for(data)).is_equal(ToolWheel.GLYPHS[&"cucumber"])


func test_shipped_tools_resolve_a_glyph() -> void:
	for id in ["bait", "smoke", "cucumber", "bandage"]:
		var data: QuickToolData = load("res://src/resources/tools/%s.tres" % id)
		assert_array(ToolWheel.glyph_for(data)).is_not_empty()


func test_wheel_starts_hidden_and_shows_on_reveal() -> void:
	var wheel := auto_free(ToolWheel.new()) as ToolWheel
	add_child(wheel)
	assert_bool(wheel.is_shown()).is_false()
	wheel.reveal()
	wheel._process(wheel.fade_in_time + 0.01)
	assert_bool(wheel.is_shown()).is_true()
	wheel._process(wheel.hold_time + wheel.fade_out_time + 0.1)
	assert_bool(wheel.is_shown()).is_false()


func test_reduced_motion_skips_the_fade() -> void:
	var wheel := auto_free(ToolWheel.new()) as ToolWheel
	add_child(wheel)
	wheel.reduce_motion = true
	wheel.reveal()
	wheel._process(0.0)
	assert_float(wheel.modulate.a).is_equal(1.0)
	wheel._process(wheel.hold_time + 0.01)
	assert_float(wheel.modulate.a).is_equal(0.0)


func test_wheel_follows_its_belt() -> void:
	var tools: Array[QuickToolData] = [_tool(&"bait", QuickToolData.Kind.BAIT, 3)]
	var belt := QuickToolBelt.new(tools)
	var wheel := auto_free(ToolWheel.new()) as ToolWheel
	wheel.belt = belt
	assert_bool(belt.changed.is_connected(wheel._on_belt_changed)).is_true()
	wheel.belt = null
	assert_bool(belt.changed.is_connected(wheel._on_belt_changed)).is_false()
