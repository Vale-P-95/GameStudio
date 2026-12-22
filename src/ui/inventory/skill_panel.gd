## Wren's skill tree (D-057), opened from the binder's bench: four branches side
## by side, three tiers each. A press learns a skill; the line below tells what
## the focused one does. Works with a pad. The notebook will take it in later.
class_name SkillPanel
extends CanvasLayer

signal closed

const BRANCHES: Array[String] = ["hunt", "combat", "craft", "explore"]

var _tree: SkillTree
var _buttons: Dictionary[StringName, Button] = {}
var _slots: Array[Button] = []
var _points: Label
var _info: Label
var _close: Button


func setup(tree: SkillTree) -> void:
	_tree = tree


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 6
	_build()
	_refresh()
	_buttons[_tree.ids()[0]].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	closed.emit()
	queue_free()


func button_of(id: StringName) -> Button:
	return _buttons.get(id)


## Learns `id` if the points and the branch allow it.
func learn(id: StringName) -> bool:
	var done := _tree.unlock(id)
	UiSounds.play(self, "ui_confirm" if done else "ui_error")
	_refresh()
	_describe(id)
	return done


func refund() -> void:
	_tree.refund_all()
	_refresh()


## Puts the next learned active skill (or nothing) in `slot`.
func cycle_slot(slot: int) -> void:
	var choices: Array[StringName] = [&""]
	for id in _tree.ids():
		if _tree.is_active(id) and _tree.is_unlocked(id) and not _tree.equipped.has(id):
			choices.append(id)
	var now := _tree.equipped[slot]
	if now != &"":
		choices.insert(1, now)
	var next := choices[(choices.find(now) + 1) % choices.size()]
	_tree.equip(slot, next)
	_refresh()


func _build() -> void:
	var shade := ColorRect.new()
	shade.color = Color(0.0, 0.0, 0.0, 0.55)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var page := PaperPanel.new(&"page", Vector2(90, 70))
	page.custom_minimum_size = Vector2(UiKit.px(1860), 0)
	centre.add_child(page)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 2)
	page.add_child(list)
	list.add_child(UiKit.label(tr("UI.SKILLS.TITLE"), 44, UiKit.title_font()))
	_points = UiKit.label("", 30)
	list.add_child(_points)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", roundi(UiKit.px(24)))
	list.add_child(columns)
	for branch in BRANCHES:
		columns.add_child(_column(branch))
	_info = UiKit.label("", 28)
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_info.custom_minimum_size.y = UiKit.px(80)
	list.add_child(_info)
	var foot := HBoxContainer.new()
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	foot.add_theme_constant_override("separation", roundi(UiKit.px(56)))
	list.add_child(foot)
	for slot in _tree.equipped.size():
		var button := _button(foot, cycle_slot.bind(slot))
		_slots.append(button)
	_button(foot, refund).text = tr("UI.SKILLS.REFUND")
	_close = _button(foot, close)
	_close.text = tr("UI.SKILLS.CLOSE")


func _column(branch: String) -> VBoxContainer:
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_theme_constant_override("separation", 0)
	column.add_child(
		UiKit.label(tr("UI.SKILLS.BRANCH_" + branch.to_upper()), 32, UiKit.title_font())
	)
	var tier := 1
	for id in _tree.ids():
		var node := _tree.info(id)
		if node["branch"] != branch:
			continue
		if int(node["tier"]) != tier:
			tier = int(node["tier"])
			column.add_child(HSeparator.new())
		var button := _button(column, learn.bind(id))
		button.add_theme_font_size_override("font_size", roundi(UiKit.px(26)))
		button.focus_entered.connect(_describe.bind(id))
		button.mouse_entered.connect(_describe.bind(id))
		_buttons[id] = button
	return column


func _button(parent: Container, pressed: Callable) -> Button:
	var button := Button.new()
	button.pressed.connect(pressed)
	parent.add_child(button)
	return button


func _refresh() -> void:
	_points.text = tr("UI.SKILLS.POINTS").format(
		{"points": _tree.available(), "total": _tree.points}
	)
	for id in _buttons:
		var learned := _tree.is_unlocked(id)
		var mark := "◆ " if learned else ("◇ " if _tree.can_unlock(id) else "· ")
		var button := _buttons[id]
		button.text = mark + _name(id) + (" (A)" if _tree.is_active(id) else "")
		# Buttons stay enabled so the focus can read every skill.
		button.modulate.a = 1.0 if learned or _tree.can_unlock(id) else 0.6
	for slot in _slots.size():
		var id := _tree.equipped[slot]
		_slots[slot].text = tr("UI.SKILLS.SLOT").format(
			{"n": slot + 1, "name": _name(id) if id != &"" else "-"}
		)


func _describe(id: StringName) -> void:
	var parts: PackedStringArray = [tr("UI.SKILL.%s_DESC" % String(id).to_upper())]
	if _tree.is_active(id):
		parts.append(tr("UI.SKILLS.ACTIVE").format({"flow": int(_tree.flow_cost(id))}))
	if _tree.is_unlocked(id):
		parts.append(tr("UI.SKILLS.OWNED"))
	else:
		parts.append(tr("UI.SKILLS.COST").format({"cost": _tree.cost(id)}))
		var needed := _tree.branch_points_needed(id)
		if _tree.spent(_tree.info(id)["branch"]) < needed:
			parts.append(tr("UI.SKILLS.NEEDS").format({"points": needed}))
	_info.text = "%s. %s" % [_name(id), "  ·  ".join(parts)]


func _name(id: StringName) -> String:
	return tr("UI.SKILL." + String(id).to_upper())
