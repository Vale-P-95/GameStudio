## The first screen: choose a land to walk into, or change the options.
class_name MainMenu
extends Control

## Lands offered, as translation key and scene.
const LANDS: Array[Array] = [
	["UI.MENU.STILLMERE", "res://src/levels/stillmere/stillmere_world.tscn"],
	["UI.MENU.CEDAR", "res://src/levels/cedar_deep/cedar_deep_world.tscn"],
	["UI.MENU.PLAINS", "res://src/levels/hollow_plains/hollow_plains_world.tscn"],
	["UI.MENU.RANGE", "res://src/levels/test_range/test_range.tscn"],
]

var _column: VBoxContainer
var _first: Button
var _language: Button
var _loading := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var shade := UiPalette.SEPIA.darkened(0.55)
	_column = MenuSheet.build(self, shade, "The Last Word of the Bestiary", 620)
	var subtitle := UiKit.label("UI.MENU.SUBTITLE", 28, null, UiKit.INK_SOFT)
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_column.add_child(subtitle)
	for land in LANDS:
		var button := MenuSheet.button(_column, land[0], enter.bind(land[1]))
		if _first == null:
			_first = button
	_column.add_child(HSeparator.new())
	MenuSheet.button(_column, "UI.MENU.GRAPHICS", _open.bind(GraphicsScreen))
	MenuSheet.button(_column, "UI.MENU.AUDIO", _open.bind(AudioScreen))
	MenuSheet.button(_column, "UI.MENU.CONTROLS", _open.bind(ControlsScreen))
	_language = MenuSheet.button(_column, "", _next_language)
	MenuSheet.button(_column, "UI.MENU.QUIT", func() -> void: get_tree().quit())
	_show_language()


## The first-launch comfort screen may take the focus: take it back after it.
func _process(_delta: float) -> void:
	if not get_tree().paused and get_viewport().gui_get_focus_owner() == null:
		_first.grab_focus()


## Loads the land at `path`, ready to play, in place of the menu.
func enter(path: String) -> void:
	if _loading:
		return
	_loading = true
	var note := UiKit.label("UI.MENU.LOADING", 34)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_column.add_child(note)
	# Two frames, so the note is on screen before the land is built.
	await get_tree().process_frame
	await get_tree().process_frame
	var tree := get_tree()
	var level: Node = (load(path) as PackedScene).instantiate()
	tree.root.add_child(level)
	tree.current_scene = level
	PlayKit.attach(level)
	queue_free()


func _open(screen: Variant) -> void:
	var child: CanvasLayer = screen.new()
	var back := get_viewport().gui_get_focus_owner()
	child.connect("closed", back.grab_focus)
	get_tree().root.add_child(child)


func _next_language() -> void:
	GameSession.language.cycle()
	_show_language()


func _show_language() -> void:
	var name := GameSession.language.display_name(GameSession.language.current())
	_language.text = tr("UI.MENU.LANGUAGE").format({"name": name})
