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


## B or Esc leaves a screen opened over the game or the book, changing
## nothing. At the first launch a choice is still asked for.
func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("ui_cancel"):
		return
	get_viewport().set_input_as_handled()
	if _was_paused:
		_close()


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
	_close()


func _close() -> void:
	get_tree().paused = _was_paused
	closed.emit()
	queue_free()


func _build() -> void:
	var column := MenuSheet.build(self, Color(0, 0, 0, 0.9), "UI.PRESETS.TITLE", 1200)
	var note := MenuStyle.label("UI.PRESETS.NOTE", 28, MenuStyle.CREAM_SOFT)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(note)
	column.add_child(MenuSheet.spacer(20))
	_sight = _switch(column, "UI.PRESETS.SIGHT", presets.sight)
	_hearing = _switch(column, "UI.PRESETS.HEARING", presets.hearing)
	_motion = _switch(column, "UI.PRESETS.MOTION", presets.motion)
	column.add_child(MenuSheet.spacer(30))
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", roundi(UiKit.px(32)))
	column.add_child(buttons)
	MenuSheet.button(buttons, "UI.PRESETS.START", confirm)
	MenuSheet.button(buttons, "UI.PRESETS.KEEP_DEFAULT", keep_default)
	MenuSheet.reveal(column)


func _switch(parent: Container, key: String, on: bool) -> CheckButton:
	var button := CheckButton.new()
	button.text = key
	button.button_pressed = on
	button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	button.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
	parent.add_child(button)
	return button
