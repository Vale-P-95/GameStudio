## "Pencil pages", opened from the book: the combat aids of the piano (B3).
## Separate switches and sliders, never a difficulty level; creatures and
## rewards stay the same. Changes apply at once and are saved on close.
class_name AssistScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## Slider rows: setting, label, min, max, step.
const ROWS: Array[Array] = [
	[&"parry_window_scale", "UI.ASSIST.PARRY", 1.0, 2.0, 0.1],
	[&"dodge_window_scale", "UI.ASSIST.DODGE", 1.0, 2.0, 0.1],
	[&"posture_scale", "UI.ASSIST.POSTURE", 1.0, 2.0, 0.1],
	[&"damage_taken_scale", "UI.ASSIST.DAMAGE", 0.25, 1.0, 0.05],
	[&"game_speed", "UI.ASSIST.SPEED", 0.7, 1.0, 0.05],
	[&"shake_strength", "UI.ASSIST.SHAKE", 0.0, 1.0, 0.1],
	[&"aim_assist", "UI.ASSIST.AIM", 0.0, 1.0, 0.1],
	[&"vibration_strength", "UI.ASSIST.VIBRATION", 0.0, 1.0, 0.1],
]

## Injected in tests; GameSession's when left empty.
var settings: AccessibilitySettings
## Where the values are kept.
var path := "user://settings.cfg"

var _was_paused := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if settings == null:
		settings = GameSession.accessibility
	var first := _build()
	_was_paused = get_tree().paused
	get_tree().paused = true
	first.grab_focus.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("bestiary"):
		get_viewport().set_input_as_handled()
		close()


## Saves the values and closes.
func close() -> void:
	settings.save_assist(path)
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _build() -> HSlider:
	var shade := ColorRect.new()
	shade.color = Color(UiPalette.PAPER, 0.96)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = 680
	column.add_theme_constant_override("separation", 14)
	centre.add_child(column)
	var title := Label.new()
	title.text = "UI.ASSIST.TITLE"
	title.add_theme_font_size_override("font_size", 32)
	title.add_theme_color_override("font_color", UiPalette.SEPIA)
	column.add_child(title)
	var note := Label.new()
	note.text = "UI.ASSIST.NOTE"
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	column.add_child(note)
	var first: HSlider
	for row in ROWS:
		var slider := _slider(column, row)
		if first == null:
			first = slider
	_switch(column, &"offscreen_indicator", "UI.ASSIST.OFFSCREEN")
	var done := Button.new()
	done.text = "UI.AUDIO.DONE"
	done.custom_minimum_size = Vector2(120, 40)
	done.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	done.pressed.connect(close)
	UiSounds.click(done)
	column.add_child(done)
	return first


func _slider(parent: Container, spec: Array) -> HSlider:
	var key: StringName = spec[0]
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	parent.add_child(row)
	var label := Label.new()
	label.text = spec[1]
	label.custom_minimum_size.x = 260
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	row.add_child(label)
	var slider := HSlider.new()
	slider.name = String(key)
	slider.min_value = spec[2]
	slider.max_value = spec[3]
	slider.step = spec[4]
	slider.value = settings.get(key)
	slider.custom_minimum_size.y = 32
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(slider)
	var percent := Label.new()
	percent.custom_minimum_size.x = 64
	percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	percent.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	percent.text = _percent(slider.value)
	row.add_child(percent)
	slider.value_changed.connect(
		func(value: float) -> void:
			_apply(key, value)
			percent.text = _percent(value)
	)
	return slider


func _switch(parent: Container, key: StringName, text: String) -> void:
	var check := CheckButton.new()
	check.name = String(key)
	check.text = text
	check.button_pressed = settings.get(key)
	for state: String in ["font_color", "font_focus_color", "font_hover_color"]:
		check.add_theme_color_override(state, UiPalette.SEPIA)
	for state: String in ["font_pressed_color", "font_hover_pressed_color"]:
		check.add_theme_color_override(state, UiPalette.LIVING_INK)
	check.toggled.connect(func(on: bool) -> void: _apply(key, on))
	parent.add_child(check)


func _apply(key: StringName, value: Variant) -> void:
	settings.set(key, value)
	if key == &"game_speed":
		Engine.time_scale = settings.game_speed


static func _percent(value: float) -> String:
	return "%d%%" % roundi(value * 100.0)
