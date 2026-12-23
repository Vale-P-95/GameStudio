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
	var column := MenuSheet.build(self, Color(0.06, 0.04, 0.03, 0.93), "UI.AUDIO.TITLE", 760)
	var first: HSlider
	for bus in AudioVolumes.BUSES:
		var slider := _slider(column, bus)
		if first == null:
			first = slider
	var row := HBoxContainer.new()
	column.add_child(row)
	var label := UiKit.label("UI.AUDIO.MONO", 30)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	var mono := MenuSheet.button(row, _on_off(volumes.mono), Callable())
	mono.custom_minimum_size.x = UiKit.px(100)
	mono.pressed.connect(
		func() -> void:
			volumes.set_mono(not volumes.mono)
			mono.text = _on_off(volumes.mono)
	)
	MenuSheet.button(column, "UI.AUDIO.DONE", close)
	column.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)
	return first


func _slider(parent: Container, bus: StringName) -> HSlider:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", roundi(UiKit.px(24)))
	parent.add_child(row)
	var label := UiKit.label(LABELS[bus], 30)
	label.custom_minimum_size.x = UiKit.px(220)
	row.add_child(label)
	var slider := HSlider.new()
	slider.name = String(bus)
	slider.max_value = 1.0
	slider.step = STEP
	slider.value = volumes.value_of(bus)
	slider.custom_minimum_size.y = UiKit.px(48)
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# The chosen slider is told by the gold stroke under it, as buttons are.
	var percent := UiKit.label(_percent(slider.value), 30, null, UiKit.INK_SOFT)
	percent.custom_minimum_size.x = UiKit.px(100)
	percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	slider.focus_entered.connect(
		func() -> void:
			label.add_theme_color_override("font_color", UiPalette.LIVING_INK)
			percent.add_theme_color_override("font_color", UiPalette.LIVING_INK)
	)
	slider.focus_exited.connect(
		func() -> void:
			label.add_theme_color_override("font_color", UiKit.INK)
			percent.add_theme_color_override("font_color", UiKit.INK_SOFT)
	)
	row.add_child(slider)
	row.add_child(percent)
	slider.value_changed.connect(
		func(value: float) -> void:
			volumes.set_value(bus, value)
			percent.text = _percent(value)
	)
	return slider


static func _on_off(on: bool) -> String:
	return "UI.GRAPHICS.ON" if on else "UI.GRAPHICS.OFF"


static func _percent(value: float) -> String:
	return "%d%%" % roundi(value * 100.0)
