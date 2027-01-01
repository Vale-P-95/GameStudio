## The player's own keys and buttons (I-101), kept in user settings. Each action
## has a keyboard or mouse binding and a gamepad one; giving an action an input
## already in use swaps the two, so nothing is ever left without one.
##
## The pause and menu actions are not listed: there is always a way back.
class_name ControlBindings
extends RefCounted

const SECTION := "controls"
## Actions the player can rebind, in the order of the screen.
const ACTIONS: Array[StringName] = [
	&"move_forward",
	&"move_back",
	&"move_left",
	&"move_right",
	&"jump",
	&"dodge",
	&"sprint",
	&"dodge_sprint",
	&"walk_toggle",
	&"crouch",
	&"attack_light",
	&"attack_heavy",
	&"block",
	&"lock_on",
	&"lock_target_prev",
	&"lock_target_next",
	&"bow",
	&"sling",
	&"sling_ammo",
	&"switch_weapon",
	&"tool_1",
	&"tool_2",
	&"tool_3",
	&"tool_4",
	&"interact",
	&"passage",
	&"bestiary",
	&"map",
]
## Keys that menus and the pause keep for themselves.
const RESERVED: Array[Key] = [KEY_ESCAPE]

## Settings file. Injected so tests can point elsewhere.
var path: String


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path


## True for a press that can become a binding.
static func can_bind(event: InputEvent) -> bool:
	var key := event as InputEventKey
	if key != null:
		return key.pressed and not key.echo and not RESERVED.has(key.physical_keycode)
	if event is InputEventMouseButton or event is InputEventJoypadButton:
		var button := event as InputEventJoypadButton
		return event.is_pressed() and (button == null or button.button_index != JOY_BUTTON_START)
	var motion := event as InputEventJoypadMotion
	return motion != null and absf(motion.axis_value) > 0.5


static func is_pad(event: InputEvent) -> bool:
	return event is InputEventJoypadButton or event is InputEventJoypadMotion


## The listed actions that this build has.
static func actions() -> Array[StringName]:
	return ACTIONS.filter(func(action: StringName) -> bool: return InputMap.has_action(action))


## The binding of `action` for the keyboard or the gamepad, or null.
static func binding(action: StringName, pad: bool) -> InputEvent:
	for event in InputMap.action_get_events(action):
		if is_pad(event) == pad:
			return event
	return null


## Binds `event` to `action` in place of the binding of the same device, gives
## that old one to whoever had `event`, and saves. With no old binding to give
## back, an input in use is refused (returns false) and nothing changes.
func rebind(action: StringName, event: InputEvent) -> bool:
	var chosen := _clean(event)
	var pad := is_pad(chosen)
	var old := binding(action, pad)
	var taken := func(other: StringName) -> bool:
		return other != action and InputMap.action_has_event(other, chosen)
	if old == null and actions().any(taken):
		return false
	for other: StringName in actions():
		if other == action or not InputMap.action_has_event(other, chosen):
			continue
		InputMap.action_erase_event(other, chosen)
		if old != null:
			InputMap.action_add_event(other, old)
	if old != null:
		InputMap.action_erase_event(action, old)
	InputMap.action_add_event(action, chosen)
	save()
	return true


## Back to the bindings the game ships with.
func reset() -> void:
	for action: StringName in actions():
		InputMap.action_erase_events(action)
		var shipped: Dictionary = ProjectSettings.get_setting("input/%s" % action, {})
		for event: InputEvent in shipped.get("events", []):
			InputMap.action_add_event(action, event)
	save()


func save() -> void:
	var config := ConfigFile.new()
	config.load(path)
	for action: StringName in actions():
		var list: Array = []
		for event in InputMap.action_get_events(action):
			list.append(_to_data(event))
		config.set_value(SECTION, action, list)
	config.save(path)


## Applies the saved bindings. Actions the file does not name keep theirs.
func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(path) != OK:
		return
	for action: StringName in actions():
		var events: Array[InputEvent] = []
		for entry: Variant in config.get_value(SECTION, action, []):
			var event := _from_data(entry)
			if event != null:
				events.append(event)
		if events.is_empty():
			continue
		InputMap.action_erase_events(action)
		for event in events:
			InputMap.action_add_event(action, event)


## A binding for every device, by key position (WASD stays put on AZERTY).
static func _clean(event: InputEvent) -> InputEvent:
	return _from_data(_to_data(event))


static func _to_data(event: InputEvent) -> Array:
	if event is InputEventKey:
		var key := event as InputEventKey
		return ["key", key.physical_keycode if key.physical_keycode else key.keycode]
	if event is InputEventMouseButton:
		return ["mouse", (event as InputEventMouseButton).button_index]
	if event is InputEventJoypadButton:
		return ["button", (event as InputEventJoypadButton).button_index]
	var motion := event as InputEventJoypadMotion
	return ["axis", motion.axis, signf(motion.axis_value)]


static func _from_data(data: Variant) -> InputEvent:
	if not data is Array or (data as Array).size() < 2:
		return null
	var entry := data as Array
	var event: InputEvent = null
	match entry[0]:
		"key":
			event = InputEventKey.new()
			event.physical_keycode = int(entry[1]) as Key
		"mouse":
			event = InputEventMouseButton.new()
			event.button_index = int(entry[1]) as MouseButton
		"button":
			event = InputEventJoypadButton.new()
			event.button_index = int(entry[1]) as JoyButton
		"axis":
			if entry.size() == 3:
				event = InputEventJoypadMotion.new()
				event.axis = int(entry[1]) as JoyAxis
				event.axis_value = float(entry[2])
	if event != null:
		event.device = -1
	return event
