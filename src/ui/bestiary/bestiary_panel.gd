## The Bestiary as a book (design section 8, "Schermate principali"): an
## index of known creatures on the left, the selected page on the right.
##
## Prototype: the page shows As found in living ink, the seen lines in
## common ink, blank space for lines still missing and the Passage once the
## creature is back. Opens with the "bestiary" action and pauses the game.
## When `catalog` has a page for the creature, the page comes from it
## (`BestiaryPageText`: categories of missing lines, heard lines, tales);
## the Notebook button shows the notes owned. The Help button lists the
## onboarding hints already shown (I-90), and the language button switches
## the game's language (docs/tech/localizzazione.md, section 4). The Map
## button turns the right side into the notebook map (MapPage, I-15, I-76).
## The tabs along the top are the notebook's four (I-76): Pages, Bench, Kit,
## Map; the collections of a land are one of the Pages.
class_name BestiaryPanel
extends CanvasLayer

const QUILL_SOUND := "res://audio/wren/wren_quill_line_01.wav"
const STATE_NAMES := {
	Bestiary.State.UNKNOWN: "Unknown",
	Bestiary.State.SIGHTED: "Sighted",
	Bestiary.State.STUDIED: "Studied",
	Bestiary.State.CATALOGUED: "Catalogued",
	Bestiary.State.REDACTED: "Redacted",
}

## Static pages; the slice catalog when left empty.
@export var catalog: BestiaryCatalog

var _paper: AudioStreamPlayer
var _quill := AudioStreamPlayer.new()
var _book: Control
var _sketch := InkSketch.new()
## Creatures whose drawing has already been made in front of the player.
var _drawn: Array[StringName] = []
var _notebook_button: Button
var _help_button: Button
var _collections_button: Button
var _pages_tab: Button
var _bench_tab: Button
var _kit_tab: Button
## Page built on demand on the right side (collections, bench, kit), or null.
var _section: Control
var _content: HBoxContainer
var _catalog_items: ItemCatalog
var _map_button: Button
var _map_page: MapPage
var _language_button: Button
var _comfort_button: Button
var _audio_button: Button
var _assist_button: Button
var _controls_button: Button
var _close_label: Label
var _showing_notebook := false
## Lines written since their page was last read, as "creature.line" (I-127).
var _fresh: Array[String] = []
var _index: ItemList
var _page: RichTextLabel
var _ids: Array[StringName] = []
var _mouse_before := Input.MOUSE_MODE_VISIBLE
## Screen opened from the book, while it is up.
var _child: CanvasLayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 10
	if catalog == null:
		catalog = load("res://src/resources/bestiary/slice_catalog.tres")
	_build()
	_book.visible = false
	Events.page_line_unlocked.connect(_on_line_written)
	_paper = AudioStreamPlayer.new()
	_paper.bus = &"UI"
	add_child(_paper)
	_quill.stream = load(QUILL_SOUND)
	_quill.bus = &"UI"
	add_child(_quill)
	GameSession.glyphs.device_changed.connect(_on_device_changed)


## The book key is read before the GUI: Tab would otherwise only move the
## focus between the book's buttons and never close it.
func _input(event: InputEvent) -> void:
	# In a land without a chart of its own the map is the one in the book.
	var asked := event.is_action_pressed("bestiary")
	asked = asked or (event is InputEventKey and event.is_action_pressed("map"))
	if asked and not is_instance_valid(_child):
		# Dialogue, bench or options hold the game: the book waits.
		if not is_open() and get_tree().paused:
			return
		toggle()
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if is_instance_valid(_child):
		return
	var button := event as InputEventJoypadButton
	if is_open() and button != null and button.pressed:
		if button.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]:
			step_tab(1 if button.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1)
			get_viewport().set_input_as_handled()
			return
	if is_open() and event.is_action_pressed("ui_cancel"):
		toggle()
		get_viewport().set_input_as_handled()


func is_open() -> bool:
	return _book.visible


## Opens or closes the book. The world waits while it is open.
func toggle() -> void:
	if not is_open() and get_tree().paused:
		return
	_book.visible = not _book.visible
	get_tree().paused = _book.visible
	if _book.visible:
		_mouse_before = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		refresh()
		_focus_tab()
	else:
		Input.mouse_mode = _mouse_before
	_play_paper("wren_page_turn" if _book.visible else "wren_book_close")


func _focus_tab() -> void:
	for tab: Button in [_pages_tab, _bench_tab, _kit_tab, _map_button]:
		if tab.button_pressed:
			tab.grab_focus()
			return
	# An empty book has not marked a tab yet.
	_pages_tab.button_pressed = true
	_pages_tab.grab_focus()


func _on_device_changed(_device: InputGlyphs.Device) -> void:
	_update_language_button()


## Rebuilds the index from the Bestiary and shows the first page.
func refresh() -> void:
	_index.clear()
	_ids.clear()
	for id in GameSession.data.creature_ids():
		if GameSession.bestiary.state_of(id) == Bestiary.State.UNKNOWN:
			continue
		var data := GameSession.data.get_creature(id)
		_ids.append(id)
		_index.add_item(tr(data.display_name))
	if catalog != null:
		for page in catalog.pages:
			var id := page.creature_id
			var known := GameSession.bestiary.state_of(id) != Bestiary.State.UNKNOWN
			known = known or not GameSession.bestiary.heard_of(id).is_empty()
			if known and not _ids.has(id):
				_ids.append(id)
				_index.add_item(tr(page.display_name))
	if _ids.is_empty():
		_page.text = "[i]%s[/i]" % tr("UI.BESTIARY.EMPTY")
		return
	_index.select(0)
	show_page(_ids[0])


## Writes the page of creature `id` on the right side.
func show_page(id: StringName) -> void:
	_show_text()
	_showing_notebook = false
	_notebook_button.text = tr("Notebook")
	var page: BestiaryPage = catalog.page(id) if catalog != null else null
	_show_sketch(id)
	if page != null:
		_page.text = _pen_new_lines(page, BestiaryPageText.page_bbcode(page, GameSession.bestiary))
		var state := GameSession.bestiary.state_of(id)
		var data := GameSession.data.get_creature(id)
		if state >= Bestiary.State.CATALOGUED and data != null and data.passage != null:
			_page.text += (
				"\n[color=#%s][b]Passage: %s[/b][/color]\n%s\n"
				% [
					UiPalette.GOLD.to_html(false),
					data.passage.display_name,
					data.passage.description
				]
			)
		return
	_page.text = page_bbcode(GameSession.data.get_creature(id), GameSession.bestiary)


## The drawing is there once the creature has been seen; it draws itself the
## first time and whenever a new line is being written.
func _show_sketch(id: StringName) -> void:
	_sketch.visible = (
		InkSketch.has_art(id) and GameSession.bestiary.state_of(id) != Bestiary.State.UNKNOWN
	)
	if not _sketch.visible:
		return
	var written := _fresh.any(func(key: String) -> bool: return key.begins_with(String(id) + "."))
	_sketch.show_creature(id, written or not _drawn.has(id))
	if not _drawn.has(id):
		_drawn.append(id)


## Wraps lines not yet read in [pen], once, so they write themselves.
func _pen_new_lines(page: BestiaryPage, text: String) -> String:
	for line in page.lines:
		var key := "%s.%s" % [page.creature_id, line.id]
		if _fresh.has(key) and is_open():
			_fresh.erase(key)
			var words := tr(line.text)
			text = text.replace(words, "[pen n=%d]%s[/pen]" % [words.length(), words])
			_quill.play()
	return text


func _on_line_written(creature_id: StringName, line_id: StringName) -> void:
	_fresh.append("%s.%s" % [creature_id, line_id])


## Switches the right side between the selected page and the notebook.
func toggle_notebook() -> void:
	UiSounds.play(self, "ui_tab")
	if _showing_notebook:
		var selected := _index.get_selected_items()
		if not selected.is_empty():
			show_page(_ids[selected[0]])
		return
	_show_text()
	_showing_notebook = true
	_notebook_button.text = tr("Pages")
	_page.text = BestiaryPageText.notebook_bbcode(catalog, GameSession.bestiary)


## Shows the help page: every hint already shown, one per line.
func show_help() -> void:
	_show_text()
	_showing_notebook = false
	_page.text = help_bbcode(GameSession.hints, tr)


## Moves to the tab `by` places along, going round (shoulder buttons).
func step_tab(by: int) -> void:
	var tabs: Array[Button] = [_pages_tab, _bench_tab, _kit_tab, _map_button]
	var at := 0
	for i in tabs.size():
		if tabs[i].button_pressed:
			at = i
	var tab := tabs[wrapi(at + by, 0, tabs.size())]
	tab.grab_focus()
	tab.pressed.emit()


## The Pages tab: the selected creature, or the empty book.
func show_pages() -> void:
	var selected := _index.get_selected_items()
	if selected.is_empty():
		_show_text()
		_page.text = "[i]%s[/i]" % tr("UI.BESTIARY.EMPTY")
	else:
		show_page(_ids[selected[0]])


## What the land holds and what has been found of it.
func show_collections() -> CollectionPage:
	var page := CollectionPage.new()
	page.setup(GameSession.collection, GameSession.collection.current_land)
	_show_section(page, _pages_tab)
	return page


func show_bench() -> PantryPage:
	var page := PantryPage.new()
	page.setup(GameSession.stores, _items())
	_show_section(page, _bench_tab)
	return page


func show_kit() -> KitPage:
	var player := get_tree().get_first_node_in_group("player") as Player
	var page := KitPage.new()
	page.setup(
		GameSession.stores, _items(), player.belt if player != null else null, GameSession.skills
	)
	_show_section(page, _kit_tab)
	return page


## Shows the map of the noted places on the right side.
func show_map() -> void:
	_play_paper("ui_map_unfold")
	_showing_notebook = false
	_clear_section()
	_map_button.button_pressed = true
	_page.visible = false
	_sketch.visible = false
	_map_page.visible = true
	var creatures: Array[CreatureData] = []
	for id in GameSession.data.creature_ids():
		if GameSession.bestiary.state_of(id) != Bestiary.State.UNKNOWN:
			creatures.append(GameSession.data.get_creature(id))
	var landmarks := get_tree().get_nodes_in_group(MapLandmark.GROUP)
	var player := get_tree().get_first_node_in_group("player") as Node3D
	_map_page.show_world(GameSession.map, landmarks, player, creatures)


## True while the right side shows the map.
func is_showing_map() -> bool:
	return _map_page != null and _map_page.visible


## Plays one of the two takes of a notebook or menu sound.
func _play_paper(sound: String) -> void:
	var takes := AudioStreamRandomizer.new()
	for i in 2:
		takes.add_stream(-1, load(PlayerSounds.DIR % [sound, i + 1]))
	_paper.stream = takes
	_paper.play()


func _show_text() -> void:
	_clear_section()
	_pages_tab.button_pressed = true
	_sketch.visible = false
	_page.visible = true
	_map_page.visible = false


func _show_section(page: Control, tab: Button) -> void:
	_clear_section()
	tab.button_pressed = true
	_showing_notebook = false
	_page.visible = false
	_sketch.visible = false
	_map_page.visible = false
	page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_section = page
	_content.add_child(page)


func _clear_section() -> void:
	if _section != null:
		_content.remove_child(_section)
		_section.queue_free()
		_section = null


func _items() -> ItemCatalog:
	if _catalog_items == null:
		_catalog_items = ItemCatalog.new()
	return _catalog_items


## BBCode for the help page. Static so tests can check it without a scene.
static func help_bbcode(book: HintBook, translate: Callable) -> String:
	var out := "[font_size=30]%s[/font_size]\n\n" % translate.call("UI.BESTIARY.HELP")
	var seen := book.help_page()
	if seen.is_empty():
		return out + "[i]%s[/i]" % translate.call("UI.BESTIARY.HELP_EMPTY")
	for hint in seen:
		out += "%s\n\n" % hint.text(translate)
	return out


func _on_comfort_pressed() -> void:
	_follow(GameSession.open_presets(), _comfort_button)


func _on_audio_pressed() -> void:
	_open_screen(AudioScreen.new(), _audio_button)


func _on_assist_pressed() -> void:
	_open_screen(AssistScreen.new(), _assist_button)


func _on_controls_pressed() -> void:
	_open_screen(ControlsScreen.new(), _controls_button)


func _open_screen(screen: CanvasLayer, back_to: Button) -> void:
	get_tree().root.add_child(screen)
	_follow(screen, back_to)


func _follow(screen: CanvasLayer, back_to: Button) -> void:
	_child = screen
	screen.connect("closed", back_to.grab_focus)


func _on_language_pressed() -> void:
	GameSession.language.cycle()
	_update_language_button()


func _update_language_button() -> void:
	var language := GameSession.language
	var label := tr("UI.BESTIARY.LANGUAGE")
	_language_button.text = label.format({"name": language.display_name(language.current())})
	var close := tr("UI.BESTIARY.CLOSE")
	_close_label.text = close.format({"key": HintData.key_label(&"bestiary")})


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and _language_button != null:
		_update_language_button()


func _tab(row: HBoxContainer, group: ButtonGroup, text: String, action: Callable) -> Button:
	var tab := Button.new()
	tab.text = text
	tab.toggle_mode = true
	tab.button_group = group
	tab.add_theme_font_override("font", UiKit.title_font())
	tab.add_theme_font_size_override("font_size", roundi(UiKit.px(34)))
	tab.pressed.connect(action)
	tab.pressed.connect(_play_paper.bind("ui_confirm"))
	row.add_child(tab)
	return tab


## BBCode for one page. Static so tests can check it without a scene.
static func page_bbcode(data: CreatureData, book: Bestiary) -> String:
	var state := book.state_of(data.id)
	var out := "[font_size=30]%s[/font_size]\n" % data.display_name
	out += "[i]%s[/i]\n\n" % STATE_NAMES.get(state, "")
	out += (
		"[color=#%s][b]As found:[/b] %s[/color]\n\n"
		% [UiPalette.LIVING_INK.to_html(false), data.page_as_found]
	)
	for line in data.page_lines:
		if book.has_line(data.id, line.id):
			out += "%s\n\n" % line.text
		else:
			out += (
				"[color=#%s]. . . . . . . . . . . .[/color]\n\n" % UiPalette.GRAPHITE.to_html(false)
			)
	if state >= Bestiary.State.CATALOGUED and data.passage != null:
		out += (
			"[color=#%s][b]Passage: %s[/b][/color]\n%s\n"
			% [UiPalette.GOLD.to_html(false), data.passage.display_name, data.passage.description]
		)
	return out


func _build() -> void:
	_book = Control.new()
	_book.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_book.theme = UiKit.build_theme()
	add_child(_book)
	var shade := ColorRect.new()
	shade.color = Color(0.05, 0.035, 0.02, 0.6)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_book.add_child(shade)

	var spread := HBoxContainer.new()
	spread.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	spread.offset_left = 40
	spread.offset_right = -40
	spread.offset_top = 24
	spread.offset_bottom = -24
	spread.add_theme_constant_override("separation", 6)
	_book.add_child(spread)

	var cover := PaperPanel.new(&"page", Vector2(80, 70))
	cover.custom_minimum_size.x = 290
	spread.add_child(cover)
	var leaf := PaperPanel.new(&"sheet", Vector2(96, 76))
	leaf.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spread.add_child(leaf)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 6)
	leaf.add_child(right)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", roundi(UiKit.px(36)))
	right.add_child(tabs)
	var group := ButtonGroup.new()
	_pages_tab = _tab(tabs, group, "UI.NOTEBOOK.PAGES", show_pages)
	_bench_tab = _tab(tabs, group, "UI.NOTEBOOK.BENCH", show_bench)
	_kit_tab = _tab(tabs, group, "UI.NOTEBOOK.KIT", show_kit)
	_map_button = _tab(tabs, group, "UI.BESTIARY.MAP", show_map)
	_content = HBoxContainer.new()
	_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_content.add_theme_constant_override("separation", 16)
	right.add_child(_content)

	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 0)
	cover.add_child(left)
	var title := Label.new()
	title.text = "UI.BESTIARY.TITLE"
	title.add_theme_font_override("font", UiKit.title_font())
	title.add_theme_font_size_override("font_size", 30)
	title.add_theme_color_override("font_color", UiKit.INK)
	left.add_child(title)
	_index = ItemList.new()
	_index.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_index.add_theme_stylebox_override("panel", UiPalette.box(Color.TRANSPARENT))
	_index.add_theme_color_override("font_color", UiPalette.SEPIA)
	_index.add_theme_color_override("font_selected_color", UiPalette.LIVING_INK)
	_index.add_theme_font_size_override("font_size", 22)
	_index.item_selected.connect(func(i: int) -> void: show_page(_ids[i]))
	left.add_child(_index)
	_notebook_button = Button.new()
	_notebook_button.text = tr("Notebook")
	_notebook_button.focus_mode = Control.FOCUS_ALL
	_notebook_button.pressed.connect(toggle_notebook)
	left.add_child(_notebook_button)
	_help_button = Button.new()
	_help_button.text = "UI.BESTIARY.HELP"
	_help_button.focus_mode = Control.FOCUS_ALL
	_help_button.pressed.connect(show_help)
	_help_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_help_button)
	_collections_button = Button.new()
	_collections_button.text = "UI.NOTEBOOK.COLLECTIONS"
	_collections_button.pressed.connect(show_collections)
	_collections_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_collections_button)
	_language_button = Button.new()
	_language_button.focus_mode = Control.FOCUS_ALL
	_language_button.pressed.connect(_on_language_pressed)
	_language_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_language_button)
	_comfort_button = Button.new()
	_comfort_button.text = "UI.BESTIARY.COMFORT"
	_comfort_button.focus_mode = Control.FOCUS_ALL
	_comfort_button.pressed.connect(_on_comfort_pressed)
	_comfort_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_comfort_button)
	_audio_button = Button.new()
	_audio_button.text = "UI.BESTIARY.AUDIO"
	_audio_button.focus_mode = Control.FOCUS_ALL
	_audio_button.pressed.connect(_on_audio_pressed)
	_audio_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_audio_button)
	_assist_button = Button.new()
	_assist_button.text = "UI.BESTIARY.ASSIST"
	_assist_button.focus_mode = Control.FOCUS_ALL
	_assist_button.pressed.connect(_on_assist_pressed)
	_assist_button.pressed.connect(_play_paper.bind("ui_confirm"))
	left.add_child(_assist_button)
	_controls_button = Button.new()
	_controls_button.text = "UI.BESTIARY.CONTROLS"
	_controls_button.focus_mode = Control.FOCUS_ALL
	_controls_button.pressed.connect(_on_controls_pressed)
	left.add_child(_controls_button)
	_close_label = Label.new()
	var hint := _close_label
	hint.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	left.add_child(hint)
	_update_language_button()

	_page = RichTextLabel.new()
	_page.bbcode_enabled = true
	_page.install_effect(PenEffect.new())
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_theme_color_override("default_color", UiKit.INK)
	for style: String in ["normal", "italics", "bold"]:
		_page.add_theme_font_override(style + "_font", UiKit.body_font())
		_page.add_theme_font_size_override(style + "_font_size", 19)
	_content.add_child(_page)
	_sketch.custom_minimum_size.x = 310
	_sketch.visible = false
	_content.add_child(_sketch)

	_map_page = MapPage.new()
	_map_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_map_page.visible = false
	_content.add_child(_map_page)
