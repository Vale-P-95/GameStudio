## Who made the game and the open works it stands on.
class_name CreditsScreen
extends CanvasLayer

signal closed

## Heading key and lines, in the order shown.
const BLOCKS: Array[Array] = [
	["UI.CREDITS.GAME", ["Valerio"]],
	["UI.CREDITS.ENGINE", ["Godot Engine (MIT)"]],
	[
		"UI.CREDITS.ADDONS",
		["Dialogue Manager, LimboAI, Phantom Camera, Terrain3D, GdUnit4, Aseprite Wizard (MIT)"]
	],
	[
		"UI.CREDITS.FONTS",
		["Fraunces, Alegreya Sans, EB Garamond, IM Fell English, Caveat, Andika (SIL OFL 1.1)"]
	],
]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 22
	var column := MenuSheet.build(self, Color(0, 0, 0, 0.9), "UI.MENU.CREDITS", 1300)
	for block in BLOCKS:
		MenuSheet.section(column, block[0])
		for text: String in block[1]:
			var label := MenuStyle.label(text, 32)
			label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			column.add_child(label)
	# The engine asks for its licence to travel with the game.
	var licence := MenuStyle.label(Engine.get_license_text(), 20, MenuStyle.CREAM_SOFT)
	licence.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.focus_mode = Control.FOCUS_ALL
	licence.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(licence)
	column.add_child(scroll)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", roundi(UiKit.px(48)))
	column.add_child(line)
	var back := MenuSheet.button(line, "UI.OPTIONS.BACK", close)
	line.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)
	back.grab_focus.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	closed.emit()
	queue_free()
