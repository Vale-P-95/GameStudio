## A place where Wren can talk to somebody: a prompt floating over a point of
## the level, and the conversation box while the game waits.
##
## Child of a StillmereWorld; `poi` names the layout point where the people are.
class_name NpcTalk
extends Node

signal talk_finished(cue: String)

const SCRIPT_PATH := "res://design/narrative/dialogue/vertical_slice.dialogue"

@export var poi := "S04a"
@export var cue := "s1_landing"
@export var radius := 6.0


## The story values the script writes. Stands in until the story state exists;
## nothing here is saved yet.
class SliceState:
	extends RefCounted
	var pim_guides := false


var state := SliceState.new()
var station: Station
var balloon: DialogueBalloon
var _was_paused := false


func _ready() -> void:
	var world := get_parent() as StillmereWorld
	if world == null:
		return
	if not world.is_node_ready():
		await world.ready
	if world.layout == null:
		return
	var key := HintData.key_label(&"interact")
	station = Station.create(tr("UI.NPC.TALK").format({"key": key}), radius)
	station.position = world.layout.poi_position(poi)
	station.used.connect(func(_player: Node3D) -> void: talk())
	add_child(station)


## Opens the conversation. Does nothing while one is running.
func talk(resource: DialogueResource = null) -> void:
	if is_instance_valid(balloon):
		return
	if resource == null:
		resource = load(SCRIPT_PATH)
	_was_paused = get_tree().paused
	get_tree().paused = true
	balloon = DialogueBalloon.open(self, resource, cue, [{"Slice": state}])
	balloon.process_mode = Node.PROCESS_MODE_ALWAYS
	balloon.finished.connect(_on_finished)


func _on_finished() -> void:
	get_tree().paused = _was_paused
	talk_finished.emit(cue)
