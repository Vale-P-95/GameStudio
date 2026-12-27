## Follows the last device used and names an action's button for it, so
## prompts show keyboard, Xbox or PlayStation wording.
class_name InputGlyphs
extends Node

## Emitted when the player switches between keyboard and a gamepad family.
signal device_changed(device: Device)

enum Device { KEYBOARD, XBOX, PLAYSTATION }

const _PAD_NAMES := {
	JOY_BUTTON_A: ["A", "✕"],
	JOY_BUTTON_B: ["B", "○"],
	JOY_BUTTON_X: ["X", "□"],
	JOY_BUTTON_Y: ["Y", "△"],
	JOY_BUTTON_LEFT_SHOULDER: ["LB", "L1"],
	JOY_BUTTON_RIGHT_SHOULDER: ["RB", "R1"],
	JOY_BUTTON_START: ["Menu", "Options"],
	JOY_BUTTON_BACK: ["View", "Create"],
	JOY_BUTTON_LEFT_STICK: ["LS", "L3"],
	JOY_BUTTON_RIGHT_STICK: ["RS", "R3"],
	JOY_BUTTON_DPAD_UP: ["D-pad ↑", "D-pad ↑"],
	JOY_BUTTON_DPAD_DOWN: ["D-pad ↓", "D-pad ↓"],
	JOY_BUTTON_DPAD_LEFT: ["D-pad ←", "D-pad ←"],
	JOY_BUTTON_DPAD_RIGHT: ["D-pad →", "D-pad →"],
	JOY_BUTTON_MISC1: ["Share", "Mute"],
}

var device := Device.KEYBOARD


func _ready() -> void:
	Input.joy_connection_changed.connect(on_joy_connection_changed)


## A pad in use that drops out pauses the game and hands prompts to the keyboard.
func on_joy_connection_changed(_pad: int, connected: bool) -> void:
	if connected or device == Device.KEYBOARD:
		return
	device = Device.KEYBOARD
	HintData.device = device
	device_changed.emit(device)
	var tree := get_tree()
	if tree.paused or tree.get_first_node_in_group("player") == null:
		return
	# The same press Esc sends, so whoever owns the pause answers it.
	var press := InputEventAction.new()
	press.action = &"pause"
	press.pressed = true
	Input.parse_input_event(press)


func _input(event: InputEvent) -> void:
	var next := device_of(event, device)
	if next != device:
		device = next
		HintData.device = device
		device_changed.emit(device)


## The device behind `event`; `current` when it says nothing (stick noise).
static func device_of(event: InputEvent, current: Device) -> Device:
	var motion := event as InputEventJoypadMotion
	if event is InputEventJoypadButton or (motion != null and absf(motion.axis_value) > 0.5):
		var pad := Input.get_joy_name(event.device).to_lower()
		for word: String in ["playstation", "dualsense", "dualshock", "ps4", "ps5", "sony"]:
			if pad.contains(word):
				return Device.PLAYSTATION
		return Device.XBOX
	if event is InputEventKey or event is InputEventMouseButton:
		return Device.KEYBOARD
	return current


## Name of a gamepad button, Xbox wording unless `for_device` is PlayStation.
static func pad_name(button_index: int, for_device: Device = Device.XBOX) -> String:
	if not _PAD_NAMES.has(button_index):
		return "Pad %d" % button_index
	return _PAD_NAMES[button_index][1 if for_device == Device.PLAYSTATION else 0]


## Name of the button bound to `action` on `for_device`, or "".
static func label(action: StringName, for_device: Device) -> String:
	if for_device == Device.KEYBOARD:
		return HintData.keyboard_label(action)
	if not InputMap.has_action(action):
		return ""
	for event in InputMap.action_get_events(action):
		var name := _event_name(event, for_device)
		if name != "":
			return name
	return ""


## Name of `event` as a gamepad input, "" for keys and mouse buttons.
static func _event_name(event: InputEvent, for_device: Device) -> String:
	var xbox := for_device == Device.XBOX
	var button := event as InputEventJoypadButton
	if button != null and _PAD_NAMES.has(button.button_index):
		return pad_name(button.button_index, for_device)
	var motion := event as InputEventJoypadMotion
	if motion == null:
		return ""
	match motion.axis:
		JOY_AXIS_TRIGGER_LEFT:
			return "LT" if xbox else "L2"
		JOY_AXIS_TRIGGER_RIGHT:
			return "RT" if xbox else "R2"
		JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y:
			return "LS" if xbox else "L"
	var right := motion.axis in [JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y]
	return ("RS" if xbox else "R") if right else ""
