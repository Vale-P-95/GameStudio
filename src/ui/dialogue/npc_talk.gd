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
## Who waits at the landing: the name in the script, the figure, and where they
## stand from the point, in metres.
const PEOPLE := [
	["Boatman", &"boatman", Vector2(-0.8, -1.1)],
	["Pim", &"pim", Vector2(1.0, 1.3)],
]
## The side of the point they turn to, where Wren comes from.
const FACING := Vector2(4.0, 0.0)

@export var poi := "S04a"
@export var cue := "s1_landing"
@export var radius := 6.0

var station: Station
## The figures in the level, by the name they have in the script.
var people: Dictionary[String, Villager] = {}
var balloon: DialogueBalloon
var _rest: Dictionary[String, StringName] = {}
var _was_paused := false
var _playing := ""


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
	_stand_people(world)


func _stand_people(world: StillmereWorld) -> void:
	for person: Array in PEOPLE:
		var offset: Vector2 = person[2]
		var spot := station.position + Vector3(offset.x, 0.0, offset.y)
		spot.y = world.height_at(spot.x, spot.z)
		var villager := Villager.create(person[1])
		villager.position = spot
		var toward := FACING - offset
		villager.rotation.y = atan2(toward.x, toward.y)
		# Breathing and gestures go on while the game waits.
		villager.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(villager)
		villager.add_child(_body())
		people[person[0]] = villager
		_rest[person[0]] = StringName(villager.animator.current_animation)


## Keeps Wren from walking through somebody.
static func _body() -> StaticBody3D:
	var body := StaticBody3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.3
	capsule.height = 1.4
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position.y = 0.7
	body.add_child(shape)
	return body


## Whoever speaks gestures; the others rest.
func _on_line(character: String) -> void:
	for who: String in people:
		var clip := &"Idle_Talking" if who == character else _rest[who]
		if people[who].animator.current_animation != String(clip):
			people[who].play(clip)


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
func talk(resource: DialogueResource = null, start := "") -> void:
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
	_playing = start if start != "" else cue
	balloon = DialogueBalloon.open(self, resource, _playing, [{"Slice": GameSession.story}])
	balloon.line_shown.connect(_on_line)
	balloon.process_mode = Node.PROCESS_MODE_ALWAYS
	balloon.finished.connect(_on_finished)


func _on_finished() -> void:
	get_tree().paused = _was_paused
	_on_line("")
	if station != null:
		station.show()
	talk_finished.emit(_playing)
