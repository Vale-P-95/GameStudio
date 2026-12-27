## The line under a menu that says which button chooses and which goes back,
## worded for the device in use.
class_name MenuFooter
extends Label

## Adds the hint for the tab keys.
var tabs := false

var _back := true


static func create(back: bool) -> MenuFooter:
	var footer := MenuFooter.new()
	footer._back = back
	footer.add_theme_font_size_override("font_size", roundi(UiKit.px(24)))
	footer.add_theme_color_override("font_color", Color(MenuStyle.CREAM_SOFT, 0.75))
	footer.add_theme_font_override("font", MenuStyle.body_font())
	return footer


func _ready() -> void:
	GameSession.glyphs.device_changed.connect(_on_device_changed)
	_write()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and is_node_ready():
		_write()


func _on_device_changed(_device: InputGlyphs.Device) -> void:
	_write()


func _write() -> void:
	var line := "%s: %s" % [_name_of(&"ui_accept"), tr("UI.FOOTER.CHOOSE")]
	if _back:
		line += "      %s: %s" % [_name_of(&"ui_cancel"), tr("UI.FOOTER.BACK")]
	if tabs:
		var keys := "Q / E"
		if GameSession.glyphs.device != InputGlyphs.Device.KEYBOARD:
			var xbox := GameSession.glyphs.device == InputGlyphs.Device.XBOX
			keys = "LB / RB" if xbox else "L1 / R1"
		line += "      %s: %s" % [keys, tr("UI.FOOTER.TAB")]
	text = line


static func _name_of(action: StringName) -> String:
	var label := HintData.key_label(action)
	if label == "Enter":
		return TranslationServer.translate("UI.KEY.ENTER")
	return "Esc" if label == "Escape" else label
