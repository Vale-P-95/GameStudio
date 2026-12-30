## The first screen: choose a land to walk into, or change the options. For now (29/12/2026) it
## opens on the harbour, the scene under work.
class_name MainMenu
extends Control

## The land a new game starts in (I-153).
const START_LAND := "res://src/levels/stillmere/stillmere_world.tscn"
## The harbour of The Narrows, to be played as it stands. Its own start place is used.
const HARBOUR := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## Lands offered only to debug builds, as translation key and scene; a land with a village
## adds the open point in its middle (x, z) and the way Wren looks there, in degrees.
const TEST_LANDS: Array[Array] = [
	[
		"UI.TRAVEL.LAND.STILLMERE",
		"res://src/levels/stillmere/stillmere_world.tscn",
		Vector2(-200, 80),
		89.0,
	],
	[
		"UI.TRAVEL.LAND.CEDAR_DEEP",
		"res://src/levels/cedar_deep/cedar_deep_world.tscn",
		Vector2(-25.5, 404),
		-12.0,
	],
	[
		"UI.TRAVEL.LAND.HOLLOW_PLAINS",
		"res://src/levels/hollow_plains/hollow_plains_world.tscn",
		Vector2(-310, 80),
		90.0,
	],
	[
		"UI.TRAVEL.LAND.NARROWS",
		"res://src/levels/narrows/narrows_world.tscn",
		Vector2(35.5, 7),
		-11.0,
	],
	[
		"UI.TRAVEL.LAND.EIGHT_VALES",
		"res://src/levels/eight_vales/eight_vales_world.tscn",
		Vector2(9, 1.2),
		-2.0,
	],
	[
		"UI.TRAVEL.LAND.SCRIVENHOLD",
		"res://src/levels/scrivenhold/scrivenhold_world.tscn",
		Vector2(1.5, 4),
		0.0,
	],
	[
		"UI.TRAVEL.LAND.FLOE",
		"res://src/levels/floe/floe_world.tscn",
		Vector2(3, 33),
		6.0,
	],
	["UI.TRAVEL.LAND.WYRMCREST", "res://src/levels/sentina/sentina_exterior.tscn"],
	["UI.TRAVEL.LAND.WYRMCREST_DEEP", "res://src/levels/sentina/sentina_graybox.tscn"],
	["UI.MENU.RANGE", "res://src/levels/test_range/test_range.tscn"],
]

var _column: VBoxContainer
var _first: Button
var _loading := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	add_child(MenuBackdrop.new())
	_column = MenuSheet.build(self, Color.TRANSPARENT, "", 620)
	_title(_column)
	_first = MenuSheet.button(_column, "UI.MENU.HARBOUR", enter.bind(HARBOUR))
	MenuSheet.button(_column, "UI.MENU.PICTURE", _open_picture)
	var saves := GameSession.save_service
	var any := false
	for slot in SaveService.SLOTS:
		any = any or saves.has_slot(slot)
	if saves.latest_slot() >= 0:
		MenuSheet.button(_column, "UI.MENU.CONTINUE", continue_game)
	MenuSheet.button(_column, "UI.MENU.NEW_GAME", _ask_new_game)
	if any:
		MenuSheet.button(_column, "UI.MENU.LOAD", _open_slots.bind(SlotsScreen.Mode.LOAD))
	MenuSheet.button(_column, "UI.MENU.OPTIONS", _open_options)
	MenuSheet.button(_column, "UI.MENU.CREDITS", _open.bind(CreditsScreen))
	MenuSheet.button(_column, "UI.MENU.QUIT", func() -> void: get_tree().quit())
	_column.add_child(MenuSheet.spacer(30))
	if OS.is_debug_build():
		_test_lands(_column)
	_column.add_child(MenuFooter.create(false))
	MenuSheet.reveal(_column)
	_open_from_the_dark.call_deferred()


## The window takes no new children while this scene is entering it: called once it has.
func _open_from_the_dark() -> void:
	ScreenFade.cover(get_tree()).lift()


## The first-launch comfort screen may take the focus: take it back after it.
func _process(_delta: float) -> void:
	if (
		not get_tree().paused
		and _column.is_visible_in_tree()
		and get_viewport().gui_get_focus_owner() == null
	):
		_first.grab_focus()


## Starts from the beginning, at the Road Gate of Stillmere, in `slot`.
func new_game(slot: int = GameSession.DEFAULT_SLOT) -> void:
	GameSession.active_slot = slot
	ChartNotes.forget(slot)
	GameSession.new_game()
	enter(START_LAND)


## Goes back to where the most recent save left Wren.
func continue_game() -> void:
	load_slot(GameSession.save_service.latest_slot())


func load_slot(slot: int) -> void:
	if slot < 0 or not GameSession.load_game(slot):
		return
	var land := GameSession.journey.land
	if land == "" or not ResourceLoader.exists(land):
		enter(START_LAND)
	else:
		enter(land, GameSession.journey.spot)


## A new game takes the first empty bookmark; with none left, one is chosen.
func _ask_new_game() -> void:
	for slot in SaveService.SLOTS:
		if not GameSession.save_service.has_slot(slot):
			new_game(slot)
			return
	_open_slots(SlotsScreen.Mode.NEW)


## Loads the land at `path`, ready to play, in place of the menu. Wren starts at
## `spot` when given, else where the land puts her (see PlayKit.open_land).
func enter(path: String, spot: Variant = null, view := NAN) -> void:
	if _loading:
		return
	_loading = true
	var fade := ScreenFade.cover(get_tree(), "UI.MENU.LOADING")
	# Two frames, so the note is on screen before the land is built.
	await get_tree().process_frame
	await get_tree().process_frame
	fade.lift_over(PlayKit.open_land(get_tree(), path, spot, view))
	queue_free()


func _open_slots(mode: SlotsScreen.Mode) -> void:
	var screen := SlotsScreen.new(mode)
	screen.chosen.connect(
		func(slot: int) -> void:
			screen.queue_free()
			if mode == SlotsScreen.Mode.NEW:
				new_game(slot)
			else:
				load_slot(slot)
	)
	_show(screen)


func _open_options() -> void:
	_show(OptionsHub.new())


## The options, opened on what weighs on the graphics card.
func _open_picture() -> void:
	var hub := OptionsHub.new()
	hub.tab = &"performance" if OptionsHub.TABS.has(&"performance") else &"video"
	_show(hub)


func _open(screen: Variant) -> void:
	_show(screen.new())


## Opens `child` over the menu and gives the focus back when it closes.
func _show(child: Node) -> void:
	var back := get_viewport().gui_get_focus_owner()
	_column.visible = false
	child.connect(
		"closed",
		func() -> void:
			_column.visible = true
			if is_instance_valid(back):
				back.grab_focus()
	)
	get_tree().root.add_child(child)


static func _title(column: VBoxContainer) -> void:
	var over := MenuStyle.label("THE LAST WORD", 40, MenuStyle.GOLD, MenuStyle.strong_font())
	column.add_child(over)
	var name := MenuStyle.label("of the Bestiary", 100, MenuStyle.CREAM, MenuStyle.title_font())
	name.add_theme_constant_override("shadow_offset_y", 3)
	name.add_theme_color_override("font_shadow_color", Color(MenuStyle.INK_SHADE, 0.7))
	for label: Label in [over, name]:
		label.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	column.add_child(name)
	column.add_child(MenuSheet.spacer(70))


## Debug builds only: walk straight into a land under test, on small wrapping lines.
func _test_lands(column: VBoxContainer) -> void:
	column.add_child(MenuStyle.label("UI.MENU.TEST_LANDS", 24, MenuStyle.GOLD))
	var line := HFlowContainer.new()
	column.add_child(line)
	for land in TEST_LANDS:
		var go := enter.bind(land[1])
		if land.size() > 2:
			go = enter.bind(land[1], land[2], land[3])
		var button := MenuSheet.button(line, land[0], go)
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(24)))
