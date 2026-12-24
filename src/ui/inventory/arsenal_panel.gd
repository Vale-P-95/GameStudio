## The weapon rack of the refuge, opened from the binder's bench: what goes in Wren's
## two melee slots and on her hip, among the weapons she owns. Works with a pad.
class_name ArsenalPanel
extends CanvasLayer

signal closed

const SLOT_LINES: Array[String] = ["UI.ARMS.SLOT_1", "UI.ARMS.SLOT_2", "UI.ARMS.SLOT_SLING"]

var _arsenal: Arsenal
var _own: Array[Weapon] = []
var _buttons: Array[Button] = []
var _numbers: Label


## `own`: the three weapons of the empty slots, two melee ones and the sling.
func setup(arsenal: Arsenal, own: Array[Weapon]) -> void:
	_arsenal = arsenal
	_own = own


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 6
	var column := MenuSheet.build(self, Color(0.0, 0.0, 0.0, 0.35), "UI.ARMS.RACK", 980)
	var owned := tr("UI.ARMS.COUNT").format({"count": _arsenal.owned.size()})
	column.add_child(UiKit.label(owned, 28))
	for slot in SLOT_LINES.size():
		var button := MenuSheet.button(column, "", cycle.bind(slot))
		button.focus_entered.connect(_describe.bind(slot))
		button.mouse_entered.connect(_describe.bind(slot))
		_buttons.append(button)
	_numbers = UiKit.label(" ", 28)
	_numbers.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_numbers)
	MenuSheet.button(column, "UI.BENCH.CLOSE", close)
	column.add_child(MenuFooter.create(true))
	_refresh()
	MenuSheet.reveal(column)
	_buttons[0].grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


## Puts the next owned weapon in `slot` (0 and 1 the hands, 2 the hip).
func cycle(slot: int) -> void:
	if slot < Arsenal.MELEE_SLOTS:
		_arsenal.cycle_melee(slot)
	else:
		_arsenal.cycle_ranged()
	_refresh()
	_describe(slot)


func close() -> void:
	closed.emit()
	queue_free()


## The weapon in `slot`, chosen or starting.
func weapon_at(slot: int) -> Weapon:
	var id := _arsenal.melee[slot] if slot < Arsenal.MELEE_SLOTS else _arsenal.ranged
	if id != &"":
		return WeaponFindsData.weapon(id)
	return _own[slot] if slot < _own.size() else null


func _describe(slot: int) -> void:
	_numbers.text = WeaponLines.numbers(weapon_at(slot))


func _refresh() -> void:
	for slot in _buttons.size():
		_buttons[slot].text = tr(SLOT_LINES[slot]).format(
			{"name": WeaponLines.name_of(weapon_at(slot))}
		)
