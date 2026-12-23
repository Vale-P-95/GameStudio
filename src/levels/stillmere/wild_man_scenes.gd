## Where the Wild Man is and when he speaks (vertical slice script, 2.1, 2.2 and 4.2):
## he stops Wren at the Boundary Oak, smells them, teaches them to read tracks, shoulders his
## club and goes home; at his glade he waits seated on a trunk, looks at his white page and,
## once the kappa is dealt with, gives advice for the lake.
##
## Whoever strikes him, or swings a weapon at him twice, is frightened off: he does not speak
## again until Wren has rested or a day has gone by.
##
## The end of his story (4.5, `wild_man_choice`) passes through the Redactor and waits for the
## plot (D-046): it is not played here.
##
## Child of a StillmereWorld, beside its NpcTalk.
class_name WildManScenes
extends Node

const SCENE := "res://src/gameplay/creatures/wild_man/wild_man.tscn"
const FIRST_TALK := "s2_wild_man"
const BOOK_TALK := "s2_wild_man_book"
const ADVICE := "s4_wild_man_advice"
## Where he leans at the oak, and the way Wren comes from (x, z).
const OAK := Vector2(-307.0, 208.5)
const OAK_LOOKS := Vector2(-265.0, 150.0)
## His seat at the glade: the middle of a fallen alder, and where he looks from there.
const SEAT := Vector2(-413.5, 314.5)
const SEAT_LOOKS := Vector2(-392.0, 292.0)
## His feet are this far in front of the middle of the trunk (m), which is this thick.
const FEET_AHEAD := 0.34
const SEAT_HEIGHT := 0.5
const LOG_MODEL := "tree_alder_log_a"
const LOG_THICKNESS := 0.92
const LOG_LODS: Array[float] = [24.0, 66.0]
## The way home, and the point of it where he starts from the oak.
const HOME_PATH := "woods_path"
## He goes the rest of the way unseen when Wren is farther than this from him and from home.
const UNSEEN := 45.0
const TALK_RADIUS := 4.0
## How near he comes to whoever he smells (m).
const SMELLING := 1.3
## What he does while a line is on screen: who speaks ("" for narration), which of their lines
## it is in the conversation, the gesture. Other lines of his get "Talk", all others "Study".
const GESTURES: Dictionary[String, Array] = {
	FIRST_TALK:
	[
		["Wild Man", 1, &"Study"],
		["", 1, &"Sniff"],
		["Wild Man", 5, &"Teach"],
		["Wild Man", 6, &"Teach"],
	],
}
const CREATURE_BEFORE := &"kappa"
const CREATURE_AFTER := &"tarantasio"

var man: WildMan
var station: Station

var _world: StillmereWorld
var _talk: NpcTalk
var _day: DayNightCycle
var _said: Dictionary[String, int] = {}
var _cue := ""
var _waiting := ""
var _angry_since := 0


## Discs of ground kept free of trees and tall grass: x, z, radius.
static func footprints() -> Array:
	return [[OAK.x, OAK.y, 2.6], [SEAT.x, SEAT.y, 3.4]]


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	if _world == null:
		return
	if not _world.is_node_ready():
		await _world.ready
	_talk = _world.get_node_or_null("NpcTalk") as NpcTalk
	_day = _world.get_node_or_null("DayNightCycle") as DayNightCycle
	if _world.layout == null or _talk == null:
		return
	_lay_trunk()
	man = (load(SCENE) as PackedScene).instantiate() as WildMan
	man.ground = _world.height_at
	add_child(man)
	man.wronged.connect(_on_wronged)
	var key := HintData.key_label(&"interact")
	station = Station.create(tr("UI.NPC.TALK").format({"key": key}), TALK_RADIUS)
	station.used.connect(func(_player: Node3D) -> void: talk(next_cue()))
	man.add_child(station)
	_world.scene_triggered.connect(_on_scene)
	_world.rested.connect(func(_poi: String, _preset: String) -> void: calm())
	_talk.talk_finished.connect(_on_talk_finished)
	Events.game_loaded.connect(func(_slot: int) -> void: place())
	place()


func _process(_delta: float) -> void:
	if man == null:
		return
	if _day != null and is_angry() and _day.day > _angry_since:
		calm()
	if _waiting != "" and not is_instance_valid(_talk.balloon):
		talk(_waiting)
	_go_unseen()
	# A station switched off takes no key press: hiding it would only hide the prompt.
	var open := next_cue() != "" and not man.is_walking() and not man.is_frightening()
	station.process_mode = PROCESS_MODE_INHERIT if open else PROCESS_MODE_DISABLED
	station.visible = open and not is_instance_valid(_talk.balloon)


## True while he does not want to speak to Wren.
func is_angry() -> bool:
	return GameSession.story.wild_man_angry


func calm() -> void:
	GameSession.story.wild_man_angry = false


## The conversation he would have now; empty when he has nothing to say.
func next_cue() -> String:
	return cue_for(GameSession.story, GameSession.bestiary)


static func cue_for(story: StoryState, bestiary: Bestiary) -> String:
	if story.wild_man_angry:
		return ""
	if not story.tracking_taught:
		return FIRST_TALK
	if not story.clue_wild_man_page:
		return BOOK_TALK
	var lake_waits := bestiary.state_of(CREATURE_AFTER) < Bestiary.State.CATALOGUED
	if bestiary.state_of(CREATURE_BEFORE) >= Bestiary.State.CATALOGUED and lake_waits:
		return "" if story.wild_man_advised else ADVICE
	return ""


## Puts him where the story wants him: under the oak, or seated at home.
func place() -> void:
	if not GameSession.story.tracking_taught:
		man.stand_at(OAK, OAK_LOOKS)
		return
	var ahead := (SEAT_LOOKS - SEAT).normalized()
	man.stand_at(SEAT + ahead * FEET_AHEAD, SEAT_LOOKS, WildMan.Rest.SEATED)


## Opens a conversation of his. He goes on moving while the world waits.
func talk(cue: String) -> void:
	_waiting = ""
	if cue == "" or man.is_frightening():
		return
	if is_instance_valid(_talk.balloon):
		_waiting = cue
		return
	_cue = cue
	_said.clear()
	man.process_mode = PROCESS_MODE_ALWAYS
	_talk.talk(null, cue)
	_talk.balloon.line_shown.connect(_on_line)
	if _world.player != null:
		_come_near(_world.player)


## Which gesture goes with line number `count` of `who` in `cue`.
static func gesture_for(cue: String, who: String, count: int) -> StringName:
	for row: Array in GESTURES.get(cue, []):
		if row[0] == who and row[1] == count:
			return row[2]
	return &"Talk" if who == "Wild Man" else &"Study"


func _on_scene(scene_id: String) -> void:
	if scene_id == FIRST_TALK and next_cue() == FIRST_TALK:
		talk(FIRST_TALK)


func _on_line(who: String) -> void:
	_said[who] = _said.get(who, 0) + 1
	man.gesture(gesture_for(_cue, who, _said[who]))


## At the first meeting he walks up to Wren to smell them. Later he only turns, if they stand
## where he would have to twist his neck.
func _come_near(player: Node3D) -> void:
	var here := Vector2(man.global_position.x, man.global_position.z)
	var there := Vector2(player.global_position.x, player.global_position.z)
	var apart := there - here
	if _cue == FIRST_TALK and apart.length() > SMELLING + 0.8:
		man.walk([there - apart.normalized() * SMELLING] as Array[Vector2])
		return
	var looks := Vector2(sin(man.rotation.y), cos(man.rotation.y))
	if absf(looks.angle_to(apart)) > deg_to_rad(65.0):
		# A small half circle on the side of Wren, that ends looking at them.
		var side := looks.rotated(signf(looks.angle_to(apart)) * PI / 2.0)
		man.walk([here + side * 0.9 + looks * 0.6, here + side * 1.0] as Array[Vector2])


func _on_talk_finished(cue: String) -> void:
	if cue != _cue:
		return
	_cue = ""
	man.process_mode = PROCESS_MODE_INHERIT
	man.settle()
	match cue:
		FIRST_TALK:
			_go_home()
		ADVICE:
			GameSession.story.wild_man_advised = true


func _go_home() -> void:
	var way: Array[Vector2] = []
	var from := OAK.distance_to(SEAT)
	for at: Array in _world.layout.paths().get(HOME_PATH, {}).get("pts", []):
		var point := Vector2(at[0], at[1])
		# Only what is ahead of him, and not the last step on Wren's side of the trunk.
		if point.distance_to(SEAT) < from - 4.0:
			way.append(point)
	man.walk(way)


## Nobody watches: he is already sitting on his trunk.
func _go_unseen() -> void:
	if not GameSession.story.tracking_taught or _world.player == null:
		return
	if man.rest == WildMan.Rest.SEATED or man.is_frightening():
		return
	if is_instance_valid(_talk.balloon):
		return
	var wren := _world.player.global_position
	var home := Vector3(SEAT.x, wren.y, SEAT.y)
	if wren.distance_to(man.global_position) > UNSEEN and wren.distance_to(home) > UNSEEN:
		place()


func _on_wronged() -> void:
	GameSession.story.wild_man_angry = true
	_waiting = ""
	_angry_since = _day.day if _day != null else 0


func _lay_trunk() -> void:
	var trunk := StaticBody3D.new()
	trunk.name = "WildManTrunk"
	trunk.collision_layer = StillmereWorld.LAYER_WORLD
	var ahead := SEAT_LOOKS - SEAT
	trunk.position = Vector3(SEAT.x, _world.height_at(SEAT.x, SEAT.y), SEAT.y)
	trunk.rotation.y = atan2(ahead.x, ahead.y)
	var size := SEAT_HEIGHT / LOG_THICKNESS
	var bark := MeshInstance3D.new()
	bark.mesh = TreeLibrary.mesh(LOG_MODEL, "alder", LOG_LODS)
	bark.scale = Vector3.ONE * size
	bark.visibility_range_end = 160.0
	trunk.add_child(bark)
	var shape := CylinderShape3D.new()
	shape.radius = SEAT_HEIGHT * 0.5
	shape.height = ArenaWood.LOG_LENGTH * size
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.rotation_degrees.z = 90.0
	collider.position.y = SEAT_HEIGHT * 0.5
	trunk.add_child(collider)
	add_child(trunk)
