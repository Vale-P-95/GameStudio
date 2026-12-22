## Shows the interface kit over a picture of Stillmere and saves a screenshot:
## godot --path . res://tools/godot/capture_ui_kit.tscn -- out.png [text scale]
extends Control

const BACKGROUND := "res://assets/art/concept/environments/stillmere-the-landing-concept.jpg"

var _scale := 1.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://ui_kit.png"
	_scale = args[1].to_float() if args.size() > 1 else 1.0
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_background()
	_menu()
	_dialogue()
	_bark()
	_subtitle()
	for _frame in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out)
	get_tree().quit()


func _text(value: String, size_px: float, font: Font = null, color := UiKit.INK) -> Label:
	return UiKit.label(value, size_px * _scale, font, color)


func _picture(piece: String, rect: Rect2) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = UiKit.art(piece)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	picture.position = rect.position * UiKit.UNIT
	picture.size = rect.size * UiKit.UNIT
	return picture


## Places a control by a rectangle of the plan (1080p).
func _place(node: Control, rect: Rect2, parent: Node = self) -> Control:
	node.position = rect.position * UiKit.UNIT
	node.size = rect.size * UiKit.UNIT
	parent.add_child(node)
	return node


func _background() -> void:
	var picture := TextureRect.new()
	picture.texture = load(BACKGROUND)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(picture)


func _menu() -> void:
	var page := PaperPanel.new(&"page", Vector2(90, 90))
	_place(page, Rect2(70, 60, 520, 640))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", roundi(UiKit.px(14)))
	page.add_child(column)
	var title := _text("The page rests", 50, UiKit.title_font())
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	var divider := _picture("divider", Rect2(0, 0, 300, 30))
	divider.custom_minimum_size = divider.size
	divider.size_flags_horizontal = SIZE_SHRINK_CENTER
	column.add_child(divider)
	var first: Button = null
	for entry: String in ["Return", "Notebook", "Settings", "Load last reading", "Quit to title"]:
		var button := Button.new()
		button.text = entry
		button.size_flags_horizontal = SIZE_SHRINK_CENTER
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(36 * _scale)))
		column.add_child(button)
		if first == null:
			first = button
	first.grab_focus.call_deferred()


func _dialogue() -> void:
	var sheet := PaperPanel.new(&"sheet", Vector2(40, 40))
	_place(sheet, Rect2(300, 780, 1350, 265))
	var body := Control.new()
	sheet.add_child(body)
	var line := _text(
		"Three nights of it. Like a bull being skinned. Nobody takes the boats out.", 34
	)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_place(line, Rect2(250, 50, 940, 130), body)
	body.add_child(_picture("quill", Rect2(1190, 120, 62, 80)))
	add_child(_picture("portrait_ring", Rect2(262, 778, 270, 285)))
	var initial := _text("B", 100, UiKit.title_font(), UiKit.INK_SOFT)
	initial.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	initial.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_place(initial, Rect2(262, 778, 270, 270))
	add_child(_picture("ribbon_name", Rect2(520, 752, 360, 86)))
	var speaker := _text("Boatman", 36, UiKit.title_font(), UiKit.RIBBON_INK)
	speaker.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place(speaker, Rect2(520, 762, 360, 50))
	var index := 0
	for answer: String in ["Show me the tracks", "Stay inside, as you were told"]:
		var slip := PaperPanel.new(&"slip", Vector2(36, 14))
		_place(slip, Rect2(1130, 590 + index * 92, 520, 80))
		var label := _text(answer, 32)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		slip.add_child(label)
		if index == 0:
			add_child(_picture("underline", Rect2(1240, 652, 300, 16)))
			add_child(_picture("quill", Rect2(1105, 592, 46, 60)))
		index += 1


func _bark() -> void:
	var slip := PaperPanel.new(&"slip", Vector2(34, 14))
	_place(slip, Rect2(790, 380, 260, 76))
	var label := _text("It stinks, too.", 28)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	slip.add_child(label)


func _subtitle() -> void:
	var strip := Panel.new()
	var box := UiPalette.box(Color(UiPalette.SEPIA, 0.86))
	box.set_corner_radius_all(4)
	strip.add_theme_stylebox_override("panel", box)
	_place(strip, Rect2(720, 40, 480, 58))
	var label := _text("◀  [low bellow, left]", 32, null, UiPalette.PAPER)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_place(label, Rect2(720, 40, 480, 58))
