## The common table of The Landing (I-118): a meal before a hunt, where each
## of the three at the table gives one clue about the next creature still to
## bring back. The clue goes into the notebook. No bonuses: only knowing.
class_name CommonTable
extends Node3D

const DATA_PATH := "res://src/levels/stillmere/data/stillmere_table.json"
const FURNITURE := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"

var _data: Dictionary = {}


func _ready() -> void:
	name = "CommonTable"
	_data = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	_build_table()
	var station := Station.create("Sit at the table  [E]", 2.6)
	station.name = "Station"
	station.used.connect(func(_player: Node3D) -> void: sit())
	add_child(station)


## The creature the table talks about now; empty when all are back.
func next_hunt() -> String:
	for id: String in _data["order"]:
		if GameSession.bestiary.state_of(StringName(id)) < Bestiary.State.CATALOGUED:
			return id
	return ""


## Eats: writes the three clues in the notebook and shows who said what.
func sit() -> ChoicePanel:
	var id := next_hunt()
	var said := PackedStringArray()
	for guest: Dictionary in _data["meals"].get(id, []):
		GameSession.bestiary.add_note(StringName(guest["note"]))
		said.append("[b]%s:[/b] %s" % [guest["who"], guest["says"]])
	var text := "\n\n".join(said)
	if said.is_empty():
		text = "Nothing left to hunt. The table talks of fish and weather."
	var panel := ChoicePanel.create("The common table", text)
	panel.add_choice("Get up")
	get_tree().root.add_child(panel)
	return panel


## The long table and its two benches of the village furniture, solid to walk into.
func _build_table() -> void:
	for piece: Array in [
		["long_table", Vector3.ZERO],
		["bench", Vector3(0.0, 0.0, 1.1)],
		["bench", Vector3(0.0, 0.0, -1.1)],
	]:
		var model := (load(FURNITURE % piece[0]) as PackedScene).instantiate() as Node3D
		model.position = piece[1]
		InteriorRoom.dress(model)
		add_child(model)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 0.8, 1.0)
	shape.shape = box
	shape.position.y = 0.4
	body.add_child(shape)
	add_child(body)
