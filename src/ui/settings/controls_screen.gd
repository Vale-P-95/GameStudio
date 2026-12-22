## Controls screen, opened from the book: every action with its key and its
## gamepad button. Choose one, then press the new input; Esc leaves it as it was.
class_name ControlsScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## Injected in tests; GameSession's when left empty.
var bindings: ControlBindings
var accessibility: AccessibilitySettings

var _was_paused := false
var _waiting: Button
var _buttons: Array[Button] = []
var _note: Label


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if bindings == null:
		bindings = GameSession.controls
	if accessibility == null:
		accessibility = GameSession.accessibility
	_build()
	_refresh()
	_was_paused = get_tree().paused
	get_tree().paused = true
	_buttons[0].grab_focus.call_deferred()


## Saves nothing more (each change is kept at once) and closes.
func close() -> void:
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


## Waits for the next press to bind the button's action.
func listen(button: Button) -> void:
	_waiting = button
	button.text = tr("UI.CONTROLS.PRESS")


## The button that shows `action` for the keyboard or the gamepad.
func button_for(action: StringName, pad: bool) -> Button:
	for button in _buttons:
		if button.get_meta(&"action") == action and button.get_meta(&"pad") == pad:
			return button
	return null


func _input(event: InputEvent) -> void:
	if _waiting == null:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_waiting = null
		_refresh()
		return
	if not ControlBindings.can_bind(event):
		return
	# A gamepad button on a keyboard slot (or the other way round) is ignored.
	get_viewport().set_input_as_handled()
	if ControlBindings.is_pad(event) != bool(_waiting.get_meta(&"pad")):
		return
	bindings.rebind(_waiting.get_meta(&"action"), event)
	_waiting = null
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if _waiting == null and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func _refresh() -> void:
	for button in _buttons:
		var pad: bool = button.get_meta(&"pad")
		var event := ControlBindings.binding(button.get_meta(&"action"), pad)
		button.text = _name_of(event)


static func _name_of(event: InputEvent) -> String:
	var name := "—"
	if event is InputEventMouseButton:
		name = HintData.mouse_label((event as InputEventMouseButton).button_index)
	elif event is InputEventKey:
		var key := event as InputEventKey
		name = OS.get_keycode_string(key.physical_keycode if key.physical_keycode else key.keycode)
	elif event is InputEventJoypadButton:
		name = InputGlyphs.pad_name((event as InputEventJoypadButton).button_index)
	elif event is InputEventJoypadMotion:
		name = _axis_name(event as InputEventJoypadMotion)
	return name


static func _axis_name(motion: InputEventJoypadMotion) -> String:
	if motion.axis == JOY_AXIS_TRIGGER_LEFT:
		return "LT"
	if motion.axis == JOY_AXIS_TRIGGER_RIGHT:
		return "RT"
	var stick := "LS" if motion.axis < JOY_AXIS_RIGHT_X else "RS"
	var vertical := motion.axis == JOY_AXIS_LEFT_Y or motion.axis == JOY_AXIS_RIGHT_Y
	var arrows := ["↑", "↓"] if vertical else ["←", "→"]
	return "%s %s" % [stick, arrows[1 if motion.axis_value > 0.0 else 0]]


func _build() -> void:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.theme = UiKit.build_theme()
	add_child(root)
	var shade := ColorRect.new()
	shade.color = Color(0.06, 0.04, 0.03, 0.72)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(centre)
	var page := PaperPanel.new(&"page", Vector2(110, 90))
	centre.add_child(page)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", roundi(UiKit.px(16)))
	page.add_child(column)
	column.add_child(_label("UI.CONTROLS.TITLE", 52, UiKit.title_font()))
	_note = _label("UI.CONTROLS.NOTE", 26, UiKit.body_font())
	column.add_child(_note)
	column.add_child(_recenter_switch())
	var header := _row(column, "")
	for key: String in ["UI.CONTROLS.KEYBOARD", "UI.CONTROLS.PAD"]:
		var title := _label(key, 28, UiKit.title_font())
		title.custom_minimum_size.x = UiKit.px(260)
		header.add_child(title)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(0, UiKit.px(560))
	scroll.follow_focus = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for action: StringName in ControlBindings.actions():
		var row := _row(list, "UI.CONTROLS." + String(action).to_upper())
		for pad: bool in [false, true]:
			var button := Button.new()
			button.custom_minimum_size.x = UiKit.px(260)
			button.add_theme_font_size_override("font_size", roundi(UiKit.px(28)))
			button.set_meta(&"action", action)
			button.set_meta(&"pad", pad)
			button.pressed.connect(listen.bind(button))
			row.add_child(button)
			_buttons.append(button)
	var footer := HBoxContainer.new()
	footer.alignment = BoxContainer.ALIGNMENT_CENTER
	footer.add_theme_constant_override("separation", roundi(UiKit.px(60)))
	column.add_child(footer)
	for entry: Array in [["UI.CONTROLS.RESET", _on_reset], ["UI.CONTROLS.CLOSE", close]]:
		var button := Button.new()
		button.text = entry[0]
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
		button.pressed.connect(entry[1])
		footer.add_child(button)


func _recenter_switch() -> CheckButton:
	var check := CheckButton.new()
	check.name = "camera_recenter"
	check.text = "UI.CONTROLS.CAMERA_RECENTER"
	check.button_pressed = accessibility.camera_recenter
	check.add_theme_font_size_override("font_size", roundi(UiKit.px(28)))
	for state: String in ["font_color", "font_focus_color", "font_hover_color"]:
		check.add_theme_color_override(state, UiKit.INK)
	check.toggled.connect(
		func(on: bool) -> void:
			accessibility.camera_recenter = on
			accessibility.save_assist(bindings.path)
	)
	return check


func _on_reset() -> void:
	bindings.reset()
	_refresh()


func _row(parent: Container, key: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", roundi(UiKit.px(24)))
	parent.add_child(row)
	var name_label := _label(key, 30, UiKit.body_font())
	name_label.custom_minimum_size.x = UiKit.px(420)
	row.add_child(name_label)
	return row


static func _label(key: String, size_px: int, font: Font) -> Label:
	return UiKit.label(key, size_px, font, UiKit.INK)
