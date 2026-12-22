## The binder's bench, opened at a rest: make kit items from the pantry and
## choose what goes in the four belt slots. Pauses the game; works with a pad.
## The notebook's Kit and Bench tabs will take its place (phase 3 of the plan).
class_name BenchPanel
extends CanvasLayer

signal closed

var _stores: Stores
var _catalog: ItemCatalog
var _tools: Array[QuickToolData] = []
var _belt: QuickToolBelt
var _recipe_buttons: Dictionary[StringName, Button] = {}
var _slot_buttons: Array[Button] = []
var _close: Button
var _was_paused: bool = false


func setup(
	stores: Stores, catalog: ItemCatalog, belt: QuickToolBelt, tools: Array[QuickToolData]
) -> void:
	_stores = stores
	_catalog = catalog
	_belt = belt
	_tools = tools


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 5
	_build()
	_refresh()
	_was_paused = get_tree().paused
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_close.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	get_tree().paused = _was_paused
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()
	queue_free()


## Makes one unit of `id`. False if the pantry falls short.
func make(id: StringName) -> bool:
	var made := _stores.craft_consumable(_catalog.get_consumable(id))
	_refresh()
	UiSounds.play(self, "ui_confirm" if made else "ui_error")
	return made


## Puts the next tool in `slot`, skipping those already in the belt.
func cycle_slot(slot: int) -> void:
	var at := _tools.find(_belt.tool_at(slot))
	var next := _belt.tools.duplicate()
	for step in range(1, _tools.size() + 1):
		var candidate := _tools[(at + step) % _tools.size()]
		if not next.has(candidate):
			next[slot] = candidate
			break
	_belt.equip(next)
	_stores.belt_tools.clear()
	for t in _belt.tools:
		_stores.belt_tools.append(t.id if t != null else &"")
	_refresh()


func _build() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.0, 0.0, 0.0, 0.35)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var page := PanelContainer.new()
	var style := UiPalette.box(UiPalette.PAPER, UiPalette.SEPIA, 2)
	style.set_content_margin_all(24.0)
	page.add_theme_stylebox_override("panel", style)
	page.custom_minimum_size = Vector2(620, 0)
	centre.add_child(page)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	page.add_child(list)
	list.add_child(_label(tr("UI.BENCH.TITLE"), 26))
	list.add_child(_label(tr("UI.BENCH.MAKE"), 20))
	var recipes := _catalog.consumables()
	recipes.sort_custom(
		func(a: ConsumableData, b: ConsumableData) -> bool: return String(a.id) < String(b.id)
	)
	for item in recipes:
		# The slice is Stillmere: later lands add their recipes when they open.
		if item.recipe.is_empty() or item.land > 1:
			continue
		var button := _button()
		button.pressed.connect(make.bind(item.id))
		list.add_child(button)
		_recipe_buttons[item.id] = button
	list.add_child(_label(tr("UI.BENCH.BELT"), 20))
	for slot in QuickToolBelt.SLOTS:
		var button := _button()
		button.pressed.connect(cycle_slot.bind(slot))
		UiSounds.click(button)
		list.add_child(button)
		_slot_buttons.append(button)
	_close = _button()
	_close.text = tr("UI.BENCH.CLOSE")
	_close.pressed.connect(close)
	UiSounds.click(_close)
	list.add_child(_close)


func _refresh() -> void:
	for id in _recipe_buttons:
		var item := _catalog.get_consumable(id)
		var costs: PackedStringArray = []
		for material_id: StringName in item.recipe:
			var material := _catalog.get_material(material_id)
			(
				costs
				. append(
					(
						tr("UI.BENCH.COST")
						. format(
							{
								"need": item.recipe[material_id],
								"name": material.display_name,
								"have": _stores.materials.get(material_id, 0),
							}
						)
					)
				)
			)
		var button := _recipe_buttons[id]
		button.text = (
			tr("UI.BENCH.RECIPE")
			. format(
				{
					"name": item.display_name,
					"cost": ", ".join(costs),
					"kit": _stores.kit.get(id, 0),
					"limit": _stores.kit_limit(item),
				}
			)
		)
		# Disabled buttons keep the focus, so a pad never loses its place.
		button.disabled = not _stores.can_pay(item.recipe)
	for slot in _slot_buttons.size():
		var t := _belt.tool_at(slot)
		_slot_buttons[slot].text = tr("UI.BENCH.SLOT").format(
			{"n": slot + 1, "name": t.display_name if t != null else "-"}
		)


## A button readable on the paper of the page, with a visible focus for the pad.
func _button() -> Button:
	var button := Button.new()
	for state in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		button.add_theme_color_override(state, UiPalette.SEPIA)
	button.add_theme_color_override("font_disabled_color", Color(UiPalette.SEPIA, 0.55))
	for state in ["normal", "hover", "pressed", "disabled"]:
		var fill := (
			Color(UiPalette.GOLD, 0.18) if state == "hover" else Color(UiPalette.SEPIA, 0.06)
		)
		var style := UiPalette.box(fill, Color(UiPalette.SEPIA, 0.45), 1)
		style.set_content_margin_all(8.0)
		button.add_theme_stylebox_override(state, style)
	button.add_theme_stylebox_override(
		"focus", UiPalette.box(Color(UiPalette.GOLD, 0.0), UiPalette.GOLD, 3)
	)
	return button


func _label(text: String, size: int) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	return label
