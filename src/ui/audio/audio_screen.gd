## Volume screen, opened from the book: four sliders and the mono switch
## (design/audio/direzione-audio.md, "Accessibilità"). Changes are heard while
## the slider moves and saved on close.
class_name AudioScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

const LABELS: Dictionary[StringName, String] = {
	&"Music": "UI.AUDIO.MUSIC",
	&"SFX": "UI.AUDIO.EFFECTS",
	&"Ambience": "UI.AUDIO.AMBIENCE",
	&"Voice": "UI.AUDIO.VOICE",
}
const STEP := 0.05

## Injected in tests; GameSession's when left empty.
var volumes: AudioVolumes

var _was_paused := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if volumes == null:
		volumes = GameSession.audio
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
	volumes.save()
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
	column.custom_minimum_size.x = 560
	column.add_theme_constant_override("separation", 14)
	centre.add_child(column)
	var title := Label.new()
	title.text = "UI.AUDIO.TITLE"
	title.add_theme_font_size_override("font_size", 32)
	title.add_theme_color_override("font_color", UiPalette.SEPIA)
	column.add_child(title)
	var first: HSlider
	for bus in AudioVolumes.BUSES:
		var slider := _slider(column, bus)
		if first == null:
			first = slider
	var mono := CheckButton.new()
	mono.text = "UI.AUDIO.MONO"
	mono.button_pressed = volumes.mono
	for state: String in ["font_color", "font_focus_color", "font_hover_color"]:
		mono.add_theme_color_override(state, UiPalette.SEPIA)
	for state: String in ["font_pressed_color", "font_hover_pressed_color"]:
		mono.add_theme_color_override(state, UiPalette.LIVING_INK)
	mono.toggled.connect(volumes.set_mono)
	column.add_child(mono)
	var done := Button.new()
	done.text = "UI.AUDIO.DONE"
	done.custom_minimum_size = Vector2(120, 40)
	done.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	done.pressed.connect(close)
	UiSounds.click(done)
	column.add_child(done)
	return first


func _slider(parent: Container, bus: StringName) -> HSlider:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	parent.add_child(row)
	var label := Label.new()
	label.text = LABELS[bus]
	label.custom_minimum_size.x = 150
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	row.add_child(label)
	var slider := HSlider.new()
	slider.name = String(bus)
	slider.max_value = 1.0
	slider.step = STEP
	slider.value = volumes.value_of(bus)
	slider.custom_minimum_size.y = 32
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(slider)
	var percent := Label.new()
	percent.custom_minimum_size.x = 56
	percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	percent.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	percent.text = _percent(slider.value)
	row.add_child(percent)
	slider.value_changed.connect(
		func(value: float) -> void:
			volumes.set_value(bus, value)
			percent.text = _percent(value)
	)
	return slider


static func _percent(value: float) -> String:
	return "%d%%" % roundi(value * 100.0)
