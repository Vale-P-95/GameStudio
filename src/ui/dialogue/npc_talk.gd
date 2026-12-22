## A place where Wren can talk to somebody: a prompt floating over a point of
## the level, and the conversation box while the game waits.
##
## Child of a StillmereWorld; `poi` names the layout point where the people are.
class_name NpcTalk
extends Node

signal talk_finished(cue: String)

## A copy of design/narrative/dialogue/: Godot ignores design/, so the game
## cannot load the original. A test keeps the two identical.
const SCRIPT_PATH := "res://src/data/dialogue/vertical_slice.dialogue"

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
	_dress_prompt()


## The prompt stays readable over Wren and the scenery, in the game's lettering.
func _dress_prompt() -> void:
	for label: Label3D in station.find_children("*", "Label3D", false, false):
		label.position.y = 2.6
		label.no_depth_test = true
		label.font = UiKit.body_font()
		label.font_size = 56
		label.outline_size = 16
		label.outline_modulate = UiKit.INK


## Opens the conversation. Does nothing while one is running.
func talk(resource: DialogueResource = null) -> void:
	if is_instance_valid(balloon):
		return
	if resource == null:
		resource = load(SCRIPT_PATH)
	if resource == null:
		push_error("NpcTalk: dialogue not loaded from %s" % SCRIPT_PATH)
		return
	_was_paused = get_tree().paused
	get_tree().paused = true
	if station != null:
		station.hide()
	balloon = DialogueBalloon.open(self, resource, cue, [{"Slice": state}])
	balloon.process_mode = Node.PROCESS_MODE_ALWAYS
	balloon.finished.connect(_on_finished)


func _on_finished() -> void:
	get_tree().paused = _was_paused
	if station != null:
		station.show()
	talk_finished.emit(cue)
