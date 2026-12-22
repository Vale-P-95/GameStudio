extends GdUnitTestSuite
## The shared interface kit (design/ui-ux/piano-interfaccia.md, section 2).


func test_every_font_writes_the_names_of_the_game() -> void:
	var fonts := [UiKit.body_font(), UiKit.title_font(), UiKit.hand_font(), UiKit.readable_font()]
	for font: Font in fonts:
		for letter in "Ḫḫàèéìòù’“”…":
			var code: int = letter.unicode_at(0)
			var found := font.has_char(code)
			for other: Font in font.get_fallbacks():
				found = found or other.has_char(code)
			assert_bool(found).override_failure_message("missing " + letter).is_true()


func test_painted_sheets_load_with_margins_inside_the_art() -> void:
	for kind: StringName in UiKit.PAPERS:
		var box := UiKit.paper_box(kind)
		var art := box.texture.get_size()
		assert_float(box.texture_margin_left + box.texture_margin_right).is_less(art.x)
		assert_float(box.texture_margin_top + box.texture_margin_bottom).is_less(art.y)


func test_stack_returns_focus_to_the_screen_below() -> void:
	var stack: ScreenStack = auto_free(ScreenStack.new())
	add_child(stack)
	var first := _screen()
	var second := _screen()
	stack.push(first)
	await get_tree().process_frame
	var button: Control = first.get_child(0)
	assert_object(stack.get_viewport().gui_get_focus_owner()).is_same(button)
	stack.push(second)
	assert_object(stack.get_viewport().gui_get_focus_owner()).is_same(second.get_child(0))
	stack.pop()
	assert_object(stack.top()).is_same(first)
	assert_object(stack.get_viewport().gui_get_focus_owner()).is_same(button)


func test_prompts_name_the_button_of_the_device_in_use() -> void:
	var press := InputEventKey.new()
	var was := InputGlyphs.Device.XBOX
	assert_int(InputGlyphs.device_of(press, was)).is_equal(InputGlyphs.Device.KEYBOARD)
	var noise := InputEventJoypadMotion.new()
	noise.axis_value = 0.1
	assert_int(InputGlyphs.device_of(noise, was)).is_equal(was)
	assert_str(InputGlyphs.label(&"ui_accept", InputGlyphs.Device.KEYBOARD)).is_not_empty()


func _screen() -> Control:
	var screen := VBoxContainer.new()
	var button := Button.new()
	button.text = "x"
	screen.add_child(button)
	return screen
