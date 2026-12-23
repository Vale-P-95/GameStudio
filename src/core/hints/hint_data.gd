## One on-screen hint (design/levels/stillmere/onboarding-15-minuti.md, section 5):
## a single line, shown once, kept afterwards on the notebook's help page.
class_name HintData
extends Resource

## The device of the last press, kept by GameSession.glyphs.
static var device := InputGlyphs.Device.KEYBOARD

## Stable id, used by the save and by the triggers.
@export var id: StringName
## Translation key of the line, e.g. `HINT.LOCK_ON`. The text may use `{key}`.
@export var text_key: String
## Input action whose key or button replaces `{key}` in the text.
@export var action: StringName
## Seconds the line stays if the player never does it; 0 keeps it until done.
@export var seconds: float = 0.0


## The translated line, with the bound key in place of `{key}`.
func text(translate: Callable = Callable()) -> String:
	var raw: String = translate.call(text_key) if translate.is_valid() else text_key
	return raw.format({"key": HintData.key_label(action)})


## The button or key to show for `action_name`: the gamepad's while the last
## press came from one, the keyboard's otherwise.
static func key_label(action_name: StringName) -> String:
	if device != InputGlyphs.Device.KEYBOARD:
		var pad := InputGlyphs.label(action_name, device)
		if pad != "":
			return pad
	return keyboard_label(action_name)


## A short label for the first key bound to `action_name`, or "" if none.
static func keyboard_label(action_name: StringName) -> String:
	if action_name == &"" or not InputMap.has_action(action_name):
		return ""
	for event in InputMap.action_get_events(action_name):
		if event is InputEventKey:
			var key_event := event as InputEventKey
			var code := key_event.physical_keycode
			if code == KEY_NONE:
				code = key_event.keycode
			return OS.get_keycode_string(code)
		if event is InputEventMouseButton:
			return mouse_label((event as InputEventMouseButton).button_index)
	return ""


## A readable, translated name for a mouse button ("KEY.MOUSE_3" -> middle click).
static func mouse_label(button_index: int) -> String:
	var key := "KEY.MOUSE_%d" % button_index
	var label := TranslationServer.translate(key)
	return "Mouse %d" % button_index if label == key else label
