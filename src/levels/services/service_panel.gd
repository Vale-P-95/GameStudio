## The page of a counter: what it sells, buys or makes (ServiceOffers). Pauses the game; works
## with a pad.
class_name ServicePanel
extends CanvasLayer

signal closed

const LINES := {
	ServiceOffers.Kind.BUY: "UI.SERVICE.LINE_BUY",
	ServiceOffers.Kind.SELL: "UI.SERVICE.LINE_SELL",
	ServiceOffers.Kind.MAKE: "UI.SERVICE.LINE_MAKE",
}

var offers: Array[ServiceOffers.Offer] = []

var _title := ""
var _stores: Stores
var _catalog: ItemCatalog
var _buttons: Array[Button] = []
var _purse: Label
var _close: Button
var _was_paused := false


func setup(row: Dictionary, stores: Stores, catalog: ItemCatalog) -> void:
	_title = row["title"]
	_stores = stores
	_catalog = catalog
	offers = ServiceOffers.of_counter(row, stores)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 6
	var column := MenuSheet.build(self, Color(0.0, 0.0, 0.0, 0.35), _title, 980)
	_purse = MenuStyle.label("", 30)
	column.add_child(_purse)
	for i in offers.size():
		var button := MenuSheet.button(column, "", take.bind(i))
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(30)))
		_buttons.append(button)
	if offers.is_empty():
		column.add_child(MenuStyle.label("UI.SERVICE.NOTHING", 30))
	_close = MenuSheet.button(column, "UI.BENCH.CLOSE", close)
	column.add_child(MenuFooter.create(true))
	_refresh()
	MenuSheet.reveal(column)
	_was_paused = get_tree().paused
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	(_buttons[0] if not _buttons.is_empty() else _close).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


## Takes the offer at `index`. Nothing happens if Wren cannot pay for it.
func take(index: int) -> bool:
	var done := ServiceOffers.take(offers[index], _stores, _catalog)
	UiSounds.play(self, "ui_item" if done else "ui_error")
	_refresh()
	return done


func close() -> void:
	get_tree().paused = _was_paused
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()
	queue_free()


func _refresh() -> void:
	_purse.text = tr("UI.ARMS.PURSE").format({"coins": _stores.coins})
	for i in _buttons.size():
		var offer := offers[i]
		var costs: PackedStringArray = []
		for id in offer.cost:
			costs.append("%s × %d" % [_name_of(id), offer.cost[id]])
		var values := {
			"name": _name_of(offer.item),
			"count": offer.count,
			"price": offer.price,
			"coins": offer.coins,
			"cost": ", ".join(costs),
			"owned": _owned(offer.item),
		}
		_buttons[i].text = tr(LINES[offer.kind]).format(values)
		# Disabled buttons keep the focus, so a pad never loses its place.
		_buttons[i].disabled = not ServiceOffers.can_take(offer, _stores)


func _owned(id: StringName) -> int:
	if _catalog.get_consumable(id) != null:
		return _stores.kit.get(id, 0) + _stores.spares.get(id, 0)
	return _stores.materials.get(id, 0)


func _name_of(id: StringName) -> String:
	var material := _catalog.get_material(id)
	if material != null:
		return tr(material.display_name)
	var consumable := _catalog.get_consumable(id)
	return tr(consumable.display_name) if consumable != null else String(id)
