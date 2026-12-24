## The line under a menu that says which button chooses and which goes back,
## worded for the device in use.
class_name MenuFooter
extends Label

var _back := true


static func create(back: bool) -> MenuFooter:
	var footer := MenuFooter.new()
	footer._back = back
	footer.add_theme_font_size_override("font_size", roundi(UiKit.px(24)))
	footer.add_theme_color_override("font_color", UiKit.INK_SOFT)
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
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
	text = line


static func _name_of(action: StringName) -> String:
	var label := HintData.key_label(action)
	return "Esc" if label == "Escape" else label
