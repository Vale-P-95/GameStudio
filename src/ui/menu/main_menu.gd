## The first screen: choose a land to walk into, or change the options.
class_name MainMenu
extends Control

## The land a new game starts in (I-153).
const START_LAND := "res://src/levels/stillmere/stillmere_world.tscn"
## Lands offered only to debug builds, as translation key and scene.
const TEST_LANDS: Array[Array] = [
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
	add_child(MenuBackdrop.new())
	_column = MenuSheet.build(self, Color.TRANSPARENT, "The Last Word of the Bestiary", 620)
	# The page lies to the left, the painting stays in sight beside it.
	(_column.get_parent().get_parent() as Control).anchor_right = 0.52
	MenuSheet.reveal(_column)
	if GameSession.save_service.has_slot(GameSession.DEFAULT_SLOT):
		_first = MenuSheet.button(_column, "UI.MENU.CONTINUE", continue_game)
	var fresh := MenuSheet.button(_column, "UI.MENU.NEW_GAME", new_game)
	if _first == null:
		_first = fresh
	if OS.is_debug_build():
		var header := UiKit.label("UI.MENU.TEST_LANDS", 24, null, UiKit.INK_SOFT)
		header.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_column.add_child(header)
		for land in TEST_LANDS:
			MenuSheet.button(_column, land[0], enter.bind(land[1]))
	_column.add_child(HSeparator.new())
	MenuSheet.button(_column, "UI.MENU.GRAPHICS", _open.bind(GraphicsScreen))
	MenuSheet.button(_column, "UI.MENU.AUDIO", _open.bind(AudioScreen))
	MenuSheet.button(_column, "UI.MENU.CONTROLS", _open.bind(ControlsScreen))
	_language = MenuSheet.button(_column, "", _next_language)
	MenuSheet.button(_column, "UI.MENU.QUIT", func() -> void: get_tree().quit())
	_column.add_child(MenuFooter.create(false))
	_show_language()
	ScreenFade.cover(get_tree()).lift.call_deferred()


## The first-launch comfort screen may take the focus: take it back after it.
func _process(_delta: float) -> void:
	if not get_tree().paused and get_viewport().gui_get_focus_owner() == null:
		_first.grab_focus()


## Starts from the beginning, at the Road Gate of Stillmere.
func new_game() -> void:
	GameSession.new_game()
	enter(START_LAND)


## Goes back to where the last save left Wren.
func continue_game() -> void:
	if not GameSession.load_game():
		return
	var land := GameSession.journey.land
	if land == "" or not ResourceLoader.exists(land):
		enter(START_LAND)
	else:
		enter(land, GameSession.journey.spot)


## Loads the land at `path`, ready to play, in place of the menu. Wren starts at
## `spot` when given, else where the land puts her.
func enter(path: String, spot: Variant = null) -> void:
	if _loading:
		return
	_loading = true
	var fade := ScreenFade.cover(get_tree(), "UI.MENU.LOADING")
	# Two frames, so the note is on screen before the land is built.
	await get_tree().process_frame
	await get_tree().process_frame
	var tree := get_tree()
	var level: Node = (load(path) as PackedScene).instantiate()
	tree.root.add_child(level)
	tree.current_scene = level
	PlayKit.attach(level)
	if spot != null and level.get("player") is Node3D:
		(level.get("player") as Node3D).global_position = spot + Vector3.UP * 0.3
	fade.lift()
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
