## Controls, from the options or the book: the camera, then every action with
## its key and its gamepad button. Choose one, then press the new input; Esc
## leaves it as it was.
class_name ControlsScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## Injected in tests; GameSession's when left empty.
var bindings: ControlBindings
## Camera settings, injected in tests; GameSession's when left empty.
var camera: CameraSettings
## Set by OptionsHub when the screen is one of its tabs.
var hub: OptionsHub

var _was_paused := false
var _waiting: Button
var _buttons: Array[Button] = []
var _first: Control
var _note: Label


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if bindings == null:
		bindings = GameSession.controls
	if camera == null:
		camera = GameSession.camera
	_build()
	_refresh()
	_was_paused = get_tree().paused
	get_tree().paused = true
	_first.grab_focus.call_deferred()


## Keys are kept at each change; the camera is saved here.
func close() -> void:
	camera.save()
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


## True while the next press will become a binding.
func is_listening() -> bool:
	return _waiting != null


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
	if bindings.rebind(_waiting.get_meta(&"action"), event) == false:
		_note.text = "UI.CONTROLS.TAKEN"
	else:
		_note.text = "UI.CONTROLS.NOTE"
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
	var body := OptionsPage.build(self, &"controls", "UI.CONTROLS.TITLE", hub)
	MenuSheet.section(body, "UI.CONTROLS.CAMERA")
	var limits := Vector3(CameraSettings.MIN_SENSITIVITY, CameraSettings.MAX_SENSITIVITY, 0.05)
	_first = MenuSheet.slider_row(
		body,
		"UI.CONTROLS.MOUSE_SPEED",
		limits,
		camera.mouse_sensitivity,
		func(value: float) -> void: camera.mouse_sensitivity = value
	)
	MenuSheet.slider_row(
		body,
		"UI.CONTROLS.STICK_SPEED",
		limits,
		camera.stick_sensitivity,
		func(value: float) -> void: camera.stick_sensitivity = value
	)
	for key: StringName in [&"invert_x", &"invert_y"]:
		var row := MenuSheet.row(body, "UI.CONTROLS." + String(key).to_upper(), Callable())
		row.text = MenuSheet.on_off(camera.get(key))
		row.pressed.connect(
			func() -> void:
				camera.set(key, not camera.get(key))
				row.text = MenuSheet.on_off(camera.get(key))
		)
	MenuSheet.section(body, "UI.CONTROLS.KEYS")
	_note = MenuStyle.label("UI.CONTROLS.NOTE", 26, MenuStyle.CREAM_SOFT)
	body.add_child(_note)
	var header := _row(body, "")
	for key: String in ["UI.CONTROLS.KEYBOARD", "UI.CONTROLS.PAD"]:
		var title := MenuStyle.label(key, 30, MenuStyle.GOLD)
		title.custom_minimum_size.x = UiKit.px(300)
		header.add_child(title)
	for action: StringName in ControlBindings.actions():
		var row := _row(body, "UI.CONTROLS." + String(action).to_upper())
		for pad: bool in [false, true]:
			var button := Button.new()
			button.custom_minimum_size.x = UiKit.px(300)
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			button.set_meta(&"action", action)
			button.set_meta(&"pad", pad)
			button.pressed.connect(listen.bind(button))
			row.add_child(button)
			_buttons.append(button)
	var reset := MenuSheet.button(body, "UI.CONTROLS.RESET", _on_reset)
	reset.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
	OptionsPage.footer(body, close, hub)


func _on_reset() -> void:
	bindings.reset()
	_refresh()


func _row(parent: Container, key: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", roundi(UiKit.px(16)))
	parent.add_child(row)
	var name_label := MenuStyle.label(key, 30)
	name_label.custom_minimum_size.x = UiKit.px(520)
	row.add_child(name_label)
	return row
