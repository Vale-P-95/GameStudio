## The collections of a land in the notebook's Pages (D-057): one row per
## family, an entry per collectible. What is missing shows one line of clue;
## what is found opens its text below. Works with a pad.
class_name CollectionPage
extends VBoxContainer

var _collection: Collection
var _land: String
var _text: Label
var _entries: Dictionary[StringName, Button] = {}


func setup(collection: Collection, land: String = "stillmere") -> void:
	_collection = collection
	_land = land


func _ready() -> void:
	add_theme_constant_override("separation", 4)
	_add_lands()
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for family in Collection.FAMILIES:
		_add_family(list, family)
	_text = UiKit.label("", 26, UiKit.hand_font())
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.custom_minimum_size.y = UiKit.px(120)
	add_child(_text)
	_describe(StringName(_collection.rows(_land)[0]["id"]))


## One button per land that holds collectibles; the shown one is marked.
func _add_lands() -> void:
	var row := HBoxContainer.new()
	add_child(row)
	var group := ButtonGroup.new()
	for land: String in Collection.LANDS:
		var button := Button.new()
		button.text = "UI.COLL.LAND.%s" % land.to_upper()
		button.toggle_mode = true
		button.button_group = group
		button.button_pressed = land == _land
		button.modulate.a = 1.0 if land == _land else 0.5
		button.pressed.connect(show_land.bind(land))
		row.add_child(button)


## Lays out the page again for `land`.
func show_land(land: String) -> void:
	if land == _land:
		return
	_land = land
	var focused := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var had_focus := focused != null and is_ancestor_of(focused)
	_entries.clear()
	for child in get_children():
		remove_child(child)
		child.queue_free()
	_ready()
	if had_focus:
		# The land buttons are the first row, in `Collection.LANDS` order.
		(get_child(0).get_child(Collection.LANDS.keys().find(land)) as Button).grab_focus()


func entry_of(id: StringName) -> Button:
	return _entries.get(id)


func shown_text() -> String:
	return _text.text


func _add_family(list: VBoxContainer, family: StringName) -> void:
	var rows := _collection.rows(_land, family)
	var title := (
		"%s  %d/%d"
		% [
			tr("UI.COLL.FAMILY.%s" % String(family).to_upper()),
			_collection.count(_land, family),
			rows.size()
		]
	)
	list.add_child(UiKit.label(title, 30, UiKit.title_font()))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", roundi(UiKit.px(24)))
	grid.add_theme_constant_override("v_separation", 0)
	list.add_child(grid)
	for row: Dictionary in rows:
		var id := StringName(row["id"])
		var found := _collection.has(id)
		var entry := Button.new()
		entry.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		entry.text = tr(Collection.key(id, "NAME")) if found else "· · · · ·"
		entry.alignment = HORIZONTAL_ALIGNMENT_LEFT
		entry.custom_minimum_size.x = UiKit.px(440)
		entry.add_theme_font_size_override("font_size", roundi(UiKit.px(26)))
		if not found:
			entry.add_theme_color_override("font_color", UiKit.INK_SOFT)
		entry.focus_entered.connect(_describe.bind(id))
		entry.pressed.connect(_describe.bind(id))
		grid.add_child(entry)
		_entries[id] = entry


func _describe(id: StringName) -> void:
	_text.text = tr(Collection.key(id, "TEXT" if _collection.has(id) else "HINT"))
