## A line left down a hole in the ice: Wren pulls it up, and the fish are back after a rest.
class_name FishingHole
extends Node3D

const SOUND := "res://audio/sfx/sfx_ice_fishing_%02d.wav"

## Unique in the land; the save remembers it among the machines.
var key := ""
var item: StringName
var count := 1

var _state: MachineState
var _stores: Stores
var _speaker := AudioStreamPlayer3D.new()


static func create(
	row: Dictionary, state: MachineState = null, stores: Stores = null
) -> FishingHole:
	var hole := FishingHole.new()
	hole.key = row["id"]
	hole.item = StringName(row["item"])
	hole.count = int(row["count"])
	hole._state = state if state != null else GameSession.machines
	hole._stores = stores if stores != null else GameSession.stores
	return hole


func _ready() -> void:
	add_to_group(Machine.GROUP)
	var station := Station.create(tr("UI.SERVICE.LINE_UP"), 1.8)
	station.position.y = 1.0
	station.used.connect(func(_player: Node3D) -> void: pull())
	add_child(station)
	_speaker.stream = Sfx.takes(SOUND)
	_speaker.bus = &"SFX"
	add_child(_speaker)


## Pulls the line up. False if it is empty until the next rest.
func pull() -> bool:
	if _state.spent.has(key):
		Events.margin_note_requested.emit(tr("UI.SERVICE.LINE_EMPTY"))
		return false
	_state.spent[key] = true
	_stores.add_material(item, count)
	if is_inside_tree():
		_speaker.play()
	Events.margin_note_requested.emit(tr("UI.SERVICE.LINE_FISH").format({"count": count}))
	return true
