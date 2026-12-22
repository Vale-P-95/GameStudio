## One screen, once, at the first launch (I-88, I-99): three switches for
## sight, hearing and motion, and a button to keep the default. Also opened
## from the book, so every choice can be changed later. The world waits.
class_name PresetScreen
extends CanvasLayer

## Emitted when the player closes the screen.
signal closed

## Injected in tests; GameSession's when left empty.
var presets: ComfortPresets
var settings: AccessibilitySettings

var _sight: CheckButton
var _hearing: CheckButton
var _motion: CheckButton
var _was_paused := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if presets == null:
		presets = GameSession.presets
	if settings == null:
		settings = GameSession.accessibility
	_build()
	_was_paused = get_tree().paused
	get_tree().paused = true
	_sight.grab_focus.call_deferred()


## Saves the switches as they are and closes.
func confirm() -> void:
	presets.sight = _sight.button_pressed
	presets.hearing = _hearing.button_pressed
	presets.motion = _motion.button_pressed
	_finish()


## Turns every switch off and closes.
func keep_default() -> void:
	presets.sight = false
	presets.hearing = false
	presets.motion = false
	_finish()


func _finish() -> void:
	presets.apply(settings)
	presets.save()
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _build() -> void:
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
	title.text = "UI.PRESETS.TITLE"
	title.add_theme_font_size_override("font_size", 32)
	title.add_theme_color_override("font_color", UiPalette.SEPIA)
	column.add_child(title)
	var note := Label.new()
	note.text = "UI.PRESETS.NOTE"
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	column.add_child(note)
	_sight = _switch(column, "UI.PRESETS.SIGHT", presets.sight)
	_hearing = _switch(column, "UI.PRESETS.HEARING", presets.hearing)
	_motion = _switch(column, "UI.PRESETS.MOTION", presets.motion)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 16)
	column.add_child(buttons)
	var start := Button.new()
	start.text = "UI.PRESETS.START"
	start.pressed.connect(confirm)
	UiSounds.click(start)
	buttons.add_child(start)
	var keep := Button.new()
	keep.text = "UI.PRESETS.KEEP_DEFAULT"
	keep.pressed.connect(keep_default)
	UiSounds.click(keep)
	buttons.add_child(keep)


func _switch(parent: Container, key: String, on: bool) -> CheckButton:
	var button := CheckButton.new()
	button.text = key
	button.button_pressed = on
	button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	button.add_theme_color_override("font_color", UiPalette.SEPIA)
	button.add_theme_color_override("font_pressed_color", UiPalette.LIVING_INK)
	parent.add_child(button)
	return button
