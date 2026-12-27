## The guides' page, opened from the bench at a refuge: the other refuges Wren has read at,
## in this land and in the others. Pauses the game; works with a pad.
class_name TravelScreen
extends CanvasLayer

signal closed
## The player chose a refuge and paid the guide: {land, id, spot}.
signal chosen(refuge: Dictionary)

## A refuge closer than this to Wren is the one she is at (m).
const HERE := 12.0
## The scenes of the castle are not named after their land.
const CASTLE_LANDS: Dictionary[String, String] = {
	LandPassages.CASTLE: "UI.TRAVEL.LAND.WYRMCREST",
	LandPassages.BILGE: "UI.TRAVEL.LAND.WYRMCREST_DEEP",
}

var _refuges: Array[Dictionary] = []
var _stores: Stores
var _fare := 0
var _buttons: Array[Button] = []
var _close: Button


## Keeps of `known` the refuges other than the one Wren stands at.
static func elsewhere(known: Array[Dictionary], land: String, at: Vector3) -> Array[Dictionary]:
	return known.filter(
		func(r: Dictionary) -> bool: return r["land"] != land or at.distance_to(r["spot"]) > HERE
	)


func setup(refuges: Array[Dictionary], stores: Stores, fare: int) -> void:
	_refuges = refuges
	_stores = stores
	_fare = fare


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 6
	var column := MenuSheet.build(self, Color(0.0, 0.0, 0.0, 0.35), "UI.TRAVEL.TITLE", 760)
	var purse := tr("UI.TRAVEL.PURSE").format({"fare": _fare, "coins": _stores.coins})
	column.add_child(MenuStyle.label(purse, 28, MenuStyle.CREAM_SOFT))
	column.add_child(MenuSheet.spacer(20))
	for refuge in _refuges:
		var button := MenuSheet.button(column, name_of(refuge), choose.bind(refuge))
		# Disabled buttons keep the focus, so a pad never loses its place.
		button.disabled = _stores.coins < _fare
		_buttons.append(button)
	_close = MenuSheet.button(column, "UI.TRAVEL.STAY", close)
	column.add_child(MenuFooter.create(true))
	MenuSheet.reveal(column)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	(_buttons[0] if not _buttons.is_empty() else _close).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


## The land and the name of a refuge, translated.
func name_of(refuge: Dictionary) -> String:
	return "%s · %s" % [tr(land_key(refuge["land"])), tr("UI.TRAVEL.REFUGE." + refuge["id"])]


## Translation key of the land at `scene_path`.
static func land_key(scene_path: String) -> String:
	if CASTLE_LANDS.has(scene_path):
		return CASTLE_LANDS[scene_path]
	return "UI.TRAVEL.LAND." + scene_path.get_file().trim_suffix("_world.tscn").to_upper()


## Pays the guide and announces the trip. Nothing happens without the fare.
func choose(refuge: Dictionary) -> void:
	if not _stores.pay({}, _fare):
		UiSounds.play(self, "ui_error")
		return
	chosen.emit(refuge)
	queue_free()


func close() -> void:
	closed.emit()
	queue_free()
