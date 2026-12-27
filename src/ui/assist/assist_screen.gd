## Accessibility, from the options or the book: the three comfort switches and
## the "pencil pages" combat aids (B3). Separate switches and sliders, never a
## difficulty level; creatures and rewards stay the same. Changes apply at once
## and are saved on close.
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
## Injected in tests; GameSession's when left empty.
var presets: ComfortPresets
## Set by OptionsHub when the screen is one of its tabs.
var hub: OptionsHub

var _was_paused := false
var _sliders: Dictionary[StringName, HSlider] = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	if settings == null:
		settings = GameSession.accessibility
	if presets == null:
		presets = GameSession.presets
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


func _build() -> Control:
	var body := OptionsPage.build(self, &"access", "UI.ASSIST.TITLE", hub)
	MenuSheet.section(body, "UI.OPTIONS.COMFORT")
	var first: Control
	for key: StringName in [&"sight", &"hearing", &"motion"]:
		var row := MenuSheet.row(body, "UI.PRESETS.SHORT_" + String(key).to_upper(), Callable())
		row.name = String(key)
		row.text = MenuSheet.on_off(presets.get(key))
		row.pressed.connect(_toggle_preset.bind(key, row))
		if first == null:
			first = row
	MenuSheet.section(body, "UI.ASSIST.TITLE")
	var note := MenuStyle.label("UI.ASSIST.NOTE", 26, MenuStyle.CREAM_SOFT)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(note)
	for spec: Array in ROWS:
		var key: StringName = spec[0]
		var slider := MenuSheet.slider_row(
			body,
			spec[1],
			Vector3(spec[2], spec[3], spec[4]),
			settings.get(key),
			func(value: float) -> void: _apply(key, value)
		)
		slider.name = String(key)
		_sliders[key] = slider
	var check := MenuSheet.row(body, "UI.ASSIST.OFFSCREEN", Callable())
	check.name = "offscreen_indicator"
	check.text = MenuSheet.on_off(settings.offscreen_indicator)
	check.pressed.connect(
		func() -> void:
			_apply(&"offscreen_indicator", not settings.offscreen_indicator)
			check.text = MenuSheet.on_off(settings.offscreen_indicator)
	)
	OptionsPage.footer(body, close, hub)
	return first


## The comfort switches also set some of the sliders below.
func _toggle_preset(key: StringName, row: Button) -> void:
	presets.set(key, not presets.get(key))
	presets.apply(settings)
	presets.save()
	row.text = MenuSheet.on_off(presets.get(key))
	for name in _sliders:
		_sliders[name].value = settings.get(name)


func _apply(key: StringName, value: Variant) -> void:
	settings.set(key, value)
	if key == &"game_speed":
		Engine.time_scale = settings.game_speed
