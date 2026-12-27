## The stall of a land's weapon maker (design/mechanics/armi-oggetti-valuta.md §8, §14):
## a few ordinary weapons and three major ones, each made once. Pauses the game; works with a pad.
class_name WeaponShopPanel
extends CanvasLayer

signal closed

## Height of the list of pieces, on the 1080-line page: the rest scrolls.
const LIST_HEIGHT := 520.0

var _land: String
var _goods: Array = []
var _stores: Stores
var _arsenal: Arsenal
var _rewards: PageRewards
var _buttons: Array[Button] = []
var _purse: Label
var _thanks: Label
var _numbers: Label
var _close: Button
var _was_paused := false


func setup(
	land: String, goods: Array, stores: Stores, arsenal: Arsenal, rewards: PageRewards
) -> void:
	_land = land
	_goods = goods
	_stores = stores
	_arsenal = arsenal
	_rewards = rewards


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 6
	var column := MenuSheet.build(self, Color(0.0, 0.0, 0.0, 0.35), "UI.ARMS.STALL", 980)
	_purse = MenuStyle.label("", 28)
	column.add_child(_purse)
	_thanks = MenuStyle.label("", 26)
	_thanks.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(_thanks)
	var list := _list(column)
	var kind := ""
	for i in _goods.size():
		if _kind(i) != kind:
			kind = _kind(i)
			var heading := MenuStyle.label(
				"UI.ARMS.KIND_" + kind, 28, MenuStyle.CREAM, MenuStyle.title_font()
			)
			list.add_child(heading)
		var button := MenuSheet.button(list, "", buy.bind(i))
		button.focus_entered.connect(_describe.bind(i))
		button.mouse_entered.connect(_describe.bind(i))
		_buttons.append(button)
	_numbers = MenuStyle.label(" ", 28)
	_numbers.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_numbers)
	_close = MenuSheet.button(column, "UI.BENCH.CLOSE", close)
	column.add_child(MenuFooter.create(true))
	_thank()
	_refresh()
	MenuSheet.reveal(column)
	_was_paused = get_tree().paused
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	(_buttons[0] if not _buttons.is_empty() else _close).grab_focus()


## The scrolling list of the pieces; the focus of a pad brings its row into view.
func _list(column: Container) -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = UiKit.px(LIST_HEIGHT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	column.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", roundi(UiKit.px(10)))
	scroll.add_child(list)
	return list


## The heading a piece stands under: MAJOR, or its family.
func _kind(index: int) -> String:
	if _goods[index].get("major", false):
		return "MAJOR"
	return String(_weapon(index).family.id).to_upper()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


## Buys the piece at `index`. Nothing happens without the coins.
func buy(index: int) -> bool:
	var done := _rewards.buy(_land, _goods[index])
	UiSounds.play(self, "ui_item" if done else "ui_error")
	_refresh()
	return done


func close() -> void:
	get_tree().paused = _was_paused
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()
	queue_free()


## What the people of the land leave here for complete pages, given on arrival.
func _thank() -> void:
	var lines: PackedStringArray = []
	var given := _rewards.give_bundles(_land)
	if not given.is_empty():
		var names: PackedStringArray = []
		for id in given:
			var material := load("res://src/resources/materials/%s.tres" % id) as MaterialData
			names.append("%s × %d" % [tr(material.display_name), given[id]])
		lines.append(tr("UI.ARMS.BUNDLE").format({"list": ", ".join(names)}))
	if _rewards.has_free_piece(_land):
		lines.append(tr("UI.ARMS.FREE_PIECE"))
	elif not _rewards.complete_pages(_land).is_empty():
		lines.append(tr("UI.ARMS.DISCOUNT"))
	_thanks.text = "\n".join(lines)
	_thanks.visible = not lines.is_empty()


func _describe(index: int) -> void:
	_numbers.text = WeaponLines.numbers(_weapon(index))


func _refresh() -> void:
	_purse.text = tr("UI.ARMS.PURSE").format({"coins": _stores.coins})
	for i in _buttons.size():
		var row: Dictionary = _goods[i]
		var price := _rewards.price(_land, row)
		var owned := _arsenal.has(StringName(row["weapon"]))
		var line := "UI.ARMS.OWNED" if owned else "UI.ARMS.PRICE"
		if not owned and price == 0:
			line = "UI.ARMS.FREE"
		_buttons[i].text = tr(line).format(
			{"name": WeaponLines.name_of(_weapon(i)), "price": price}
		)
		# Disabled buttons keep the focus, so a pad never loses its place.
		_buttons[i].disabled = owned or _stores.coins < price


func _weapon(index: int) -> Weapon:
	return WeaponFindsData.weapon(StringName(_goods[index]["weapon"]))
