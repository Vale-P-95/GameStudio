## The common table of The Landing (I-118): a meal before a hunt, where each
## of the three at the table gives one clue about the next creature still to
## bring back. The clue goes into the notebook. No bonuses: only knowing.
class_name CommonTable
extends Node3D

const DATA_PATH := "res://src/levels/stillmere/data/stillmere_table.json"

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


func _build_table() -> void:
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.36, 0.25, 0.16)
	# Placeholder of boxes until the table is modelled: top, two benches, legs.
	for piece: Array in [
		[Vector3(2.6, 0.1, 1.0), Vector3(0.0, 0.8, 0.0)],
		[Vector3(2.4, 0.08, 0.32), Vector3(0.0, 0.45, 0.85)],
		[Vector3(2.4, 0.08, 0.32), Vector3(0.0, 0.45, -0.85)],
		[Vector3(0.12, 0.78, 0.8), Vector3(1.1, 0.39, 0.0)],
		[Vector3(0.12, 0.78, 0.8), Vector3(-1.1, 0.39, 0.0)],
	]:
		var box := BoxMesh.new()
		box.size = piece[0]
		var mesh := MeshInstance3D.new()
		mesh.mesh = box
		mesh.material_override = wood
		mesh.position = piece[1]
		add_child(mesh)
