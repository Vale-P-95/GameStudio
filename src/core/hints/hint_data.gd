## One on-screen hint (design/levels/stillmere/onboarding-15-minuti.md, section 5):
## a single line, shown once, kept afterwards on the notebook's help page.
class_name HintData
extends Resource

## Stable id, used by the save and by the triggers.
@export var id: StringName
## Translation key of the line, e.g. `HINT.LOCK_ON`. The text may use `{key}`.
@export var text_key: String
## Input action whose key or button replaces `{key}` in the text.
@export var action: StringName


## The translated line, with the bound key in place of `{key}`.
func text(translate: Callable = Callable()) -> String:
	var raw: String = translate.call(text_key) if translate.is_valid() else text_key
	return raw.format({"key": HintData.key_label(action)})


## A short label for the first key bound to `action_name`, or "" if none.
static func key_label(action_name: StringName) -> String:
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
			return "Mouse %d" % (event as InputEventMouseButton).button_index
	return ""
