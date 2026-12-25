## A high place from which Wren writes on the map every place it looks over.
class_name Lookout
extends Node3D

## Emitted when at least one new place has been written.
signal seen

## Places written from here (MapLandmark ids).
var shows: Array[StringName] = []
## Horizontal reach (m) around the node, which stands at the height Wren has to climb to.
var reach := 6.0
## What Wren notes in the margin the first time.
var line := ""
## Where the places are written. Defaults to GameSession.map; set in tests.
var knowledge: MapKnowledge

var _player: Node3D


func _ready() -> void:
	if knowledge == null:
		knowledge = GameSession.map


func _physics_process(_delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group(&"player") as Node3D
		if _player == null:
			return
	look_from(_player.global_position)


## Writes the places if `at` is up here. True if something new was written.
func look_from(at: Vector3) -> bool:
	if at.y < global_position.y or not MapKnowledge.in_reach(global_position, at, reach):
		return false
	var added := false
	for id in shows:
		added = knowledge.note(id) or added
	set_physics_process(false)
	if added:
		seen.emit()
		Events.margin_note_requested.emit(tr(line))
	return added
