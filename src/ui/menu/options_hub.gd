## "Opzioni": one screen per tab, changed with the shoulder buttons, Q and E or
## a click on the tab. Closing any tab leaves the options.
class_name OptionsHub
extends Node

signal closed

## Tab id and title key, in the order shown.
const TABS: Dictionary[StringName, String] = {
	&"game": "UI.OPTIONS.GAME",
	&"video": "UI.OPTIONS.VIDEO",
	&"performance": "UI.OPTIONS.PERFORMANCE",
	&"audio": "UI.OPTIONS.AUDIO",
	&"controls": "UI.OPTIONS.CONTROLS",
	&"access": "UI.OPTIONS.ACCESS",
}

var tab: StringName = &"game"
var screen: CanvasLayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	show_tab(tab)


## Leaves the current tab, saving it, and opens `next`.
func show_tab(next: StringName) -> void:
	if is_instance_valid(screen):
		screen.closed.disconnect(_on_screen_closed)
		screen.close()
		# Gone from the picture and from input at once, not at the frame's end.
		screen.get_parent().remove_child(screen)
	tab = next
	screen = _make(next)
	screen.set("hub", self)
	screen.connect("closed", _on_screen_closed)
	add_child(screen)


func _input(event: InputEvent) -> void:
	var step := 0
	var pad := event as InputEventJoypadButton
	var key := event as InputEventKey
	if pad != null and pad.pressed:
		if pad.button_index == JOY_BUTTON_LEFT_SHOULDER:
			step = -1
		elif pad.button_index == JOY_BUTTON_RIGHT_SHOULDER:
			step = 1
	elif key != null and key.pressed and not key.echo:
		if key.physical_keycode in [KEY_Q, KEY_PAGEUP]:
			step = -1
		elif key.physical_keycode in [KEY_E, KEY_PAGEDOWN]:
			step = 1
	# A screen waiting for a new key keeps every press for itself.
	if step == 0 or (screen is ControlsScreen and (screen as ControlsScreen).is_listening()):
		return
	get_viewport().set_input_as_handled()
	var ids := TABS.keys()
	show_tab(ids[posmod(ids.find(tab) + step, ids.size())])


func _on_screen_closed() -> void:
	closed.emit()
	queue_free()


static func _make(id: StringName) -> CanvasLayer:
	match id:
		&"video":
			return GraphicsScreen.new()
		&"performance":
			var screen_of_weight := GraphicsScreen.new()
			screen_of_weight.page = id
			return screen_of_weight
		&"audio":
			return AudioScreen.new()
		&"controls":
			return ControlsScreen.new()
		&"access":
			return AssistScreen.new()
	return GameScreen.new()
