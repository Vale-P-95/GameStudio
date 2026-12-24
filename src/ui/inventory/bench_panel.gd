## The binder's bench, opened at a rest: make kit items from the pantry and
## choose what goes in the four belt slots. Pauses the game; works with a pad.
## The notebook's Kit and Bench tabs will take its place (phase 3 of the plan).
class_name BenchPanel
extends CanvasLayer

signal closed
## The player asked the guides of the refuge to travel.
signal travel_requested
## The player wants to choose the weapons to carry.
signal weapons_requested

## True when another refuge can be reached from here.
var can_travel := false
## True when the rack holds something to choose from.
var can_choose_weapons := false

var _stores: Stores
var _catalog: ItemCatalog
var _tools: Array[QuickToolData] = []
var _belt: QuickToolBelt
var _recipe_buttons: Dictionary[StringName, Button] = {}
var _slot_buttons: Array[Button] = []
var _close: Button
var _was_paused: bool = false
var _skills: SkillTree


func setup(
	stores: Stores,
	catalog: ItemCatalog,
	belt: QuickToolBelt,
	tools: Array[QuickToolData],
	skills: SkillTree = null
) -> void:
	_stores = stores
	_catalog = catalog
	_belt = belt
	_tools = tools
	_skills = skills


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


func _ask_to_travel() -> void:
	close()
	travel_requested.emit()


## The skill tree over the bench; back returns here.
func open_skills() -> SkillPanel:
	var panel := SkillPanel.new()
	panel.setup(_skills)
	add_child(panel)
	panel.closed.connect(_close.grab_focus)
	return panel


## Makes one unit of `id`. False if the pantry falls short.
func make(id: StringName) -> bool:
	var made := _stores.craft_consumable(_catalog.get_consumable(id))
	_refresh()
	UiSounds.play(self, "ui_item" if made else "ui_error")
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


## Gives the focus back to the page when a sheet over it closes.
func focus_close() -> void:
	_close.grab_focus()


func _build() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.0, 0.0, 0.0, 0.35)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var page := PaperPanel.new(&"page", Vector2(110, 120))
	page.custom_minimum_size = Vector2(UiKit.px(1080), 0)
	centre.add_child(page)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 4)
	page.add_child(list)
	list.add_child(UiKit.label(tr("UI.BENCH.TITLE"), 48, UiKit.title_font()))
	list.add_child(UiKit.label(tr("UI.BENCH.MAKE"), 34, UiKit.title_font()))
	var recipes := _catalog.consumables()
	recipes.sort_custom(
		func(a: ConsumableData, b: ConsumableData) -> bool: return String(a.id) < String(b.id)
	)
	for item in recipes:
		# The slice is Stillmere: later lands add their recipes when they open.
		if item.recipe.is_empty() or item.land > 1:
			continue
		var button := Button.new()
		button.pressed.connect(make.bind(item.id))
		list.add_child(button)
		_recipe_buttons[item.id] = button
	list.add_child(UiKit.label(tr("UI.BENCH.BELT"), 34, UiKit.title_font()))
	for slot in QuickToolBelt.SLOTS:
		var button := Button.new()
		button.pressed.connect(cycle_slot.bind(slot))
		UiSounds.click(button)
		list.add_child(button)
		_slot_buttons.append(button)
	if _skills != null:
		var skills := Button.new()
		skills.text = tr("UI.SKILLS.OPEN")
		skills.pressed.connect(open_skills)
		list.add_child(skills)
	if can_choose_weapons:
		var weapons := Button.new()
		weapons.text = tr("UI.ARMS.OPEN")
		weapons.pressed.connect(weapons_requested.emit)
		UiSounds.click(weapons)
		list.add_child(weapons)
	if can_travel:
		var travel := Button.new()
		travel.text = tr("UI.TRAVEL.OPEN")
		travel.pressed.connect(_ask_to_travel)
		UiSounds.click(travel)
		list.add_child(travel)
	_close = Button.new()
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
								"name": tr(material.display_name),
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
					"name": tr(item.display_name),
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
			{"n": slot + 1, "name": tr(t.display_name) if t != null else "-"}
		)
