## The bookmarks: three saved games, to load one, to choose where a new game
## goes, or to delete one.
class_name SlotsScreen
extends CanvasLayer

signal closed
## The slot the player settled on (any question already answered).
signal chosen(slot: int)

enum Mode { LOAD, NEW }

var mode := Mode.LOAD
## Injected in tests; GameSession's when left empty.
var saves: SaveService

var _list: VBoxContainer


func _init(which := Mode.LOAD) -> void:
	mode = which


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 22
	if saves == null:
		saves = GameSession.save_service
	var title := "UI.SLOTS.LOAD" if mode == Mode.LOAD else "UI.SLOTS.NEW"
	var column := MenuSheet.build(self, Color(0, 0, 0, 0.9), title, 1300)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", roundi(UiKit.px(18)))
	column.add_child(_list)
	_fill()
	column.add_child(MenuSheet.spacer(30))
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", roundi(UiKit.px(48)))
	column.add_child(line)
	MenuSheet.button(line, "UI.OPTIONS.BACK", close)
	line.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)


func _input(event: InputEvent) -> void:
	# A question on top keeps the presses for itself.
	if get_child_count() > 1:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	closed.emit()
	queue_free()


## One line of text for what a slot holds.
static func describe(slot: int, info: Dictionary) -> String:
	var name := TranslationServer.translate("UI.SLOTS.NAME").format({"number": slot + 1})
	if info.is_empty():
		return "%s  ·  %s" % [name, TranslationServer.translate("UI.SLOTS.EMPTY")]
	if not info.get("ok", false):
		return "%s  ·  %s" % [name, TranslationServer.translate("UI.SLOTS.BROKEN")]
	var parts: Array[String] = [name, land_name(info.get("land", ""))]
	var when: int = info.get("saved_at", 0)
	if when > 0:
		var bias: int = Time.get_time_zone_from_system()["bias"]
		var date := Time.get_datetime_dict_from_unix_time(when + bias * 60)
		parts.append(
			(
				"%02d/%02d/%d %02d:%02d"
				% [date["day"], date["month"], date["year"], date["hour"], date["minute"]]
			)
		)
	var pages := str(TranslationServer.translate("UI.SLOTS.PAGES"))
	parts.append(pages.format({"count": info.get("pages", 0)}))
	return "  ·  ".join(parts)


## The name of the land of a level scene, as written on a bookmark.
static func land_name(path: String) -> String:
	if path == "":
		path = MainMenu.START_LAND
	return path.get_base_dir().get_file().capitalize()


func _fill() -> void:
	for child in _list.get_children():
		_list.remove_child(child)
		child.queue_free()
	var first: Button
	for slot in SaveService.SLOTS:
		var info := saves.peek(slot)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", roundi(UiKit.px(24)))
		_list.add_child(line)
		var pick := MenuSheet.button(line, describe(slot, info), _pick.bind(slot))
		pick.custom_minimum_size = Vector2(UiKit.px(1040), UiKit.px(76))
		pick.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
		pick.disabled = mode == Mode.LOAD and not info.get("ok", false)
		if not info.is_empty():
			var drop := MenuSheet.button(line, "UI.SLOTS.DELETE", _ask_delete.bind(slot))
			drop.add_theme_font_size_override("font_size", roundi(UiKit.px(30)))
		if first == null and not pick.disabled:
			first = pick
	if first != null:
		first.grab_focus.call_deferred()


func _pick(slot: int) -> void:
	if mode == Mode.NEW and not saves.peek(slot).is_empty():
		ConfirmDialog.ask(self, "UI.CONFIRM.OVERWRITE", chosen.emit.bind(slot))
	else:
		chosen.emit(slot)


func _ask_delete(slot: int) -> void:
	ConfirmDialog.ask(
		self,
		"UI.CONFIRM.DELETE",
		func() -> void:
			saves.delete_slot(slot)
			_fill()
	)
