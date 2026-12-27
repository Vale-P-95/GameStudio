## The ways between two lands that touch: the road and the boat from Stillmere to the castle of
## Wyrmcrest, and the doors between the castle and its bilges. Near one of them the interact key
## takes Wren to its other end. Ends and texts come from data/passages.json.
class_name LandPassages
extends Node3D

const CASTLE := "res://src/levels/sentina/sentina_exterior.tscn"
const BILGE := "res://src/levels/sentina/sentina_graybox.tscn"
const FILE := "res://src/levels/travel/data/passages.json"
const LAMP_COLOUR := Color(1.0, 0.7, 0.38)
const LAMP_REACH := 7.0
const DOOR_SOUND := "res://audio/sfx/sfx_door_open_01.wav"
## An end on another floor is out of reach (m); on a slope an end sets its own "rise".
const FLOOR_GAP := 1.6

## The end Wren left the other land by: going back leads there again, when two ways meet in one.
static var _came_by := ""

## Ends in this land: {id, at (Vector3), reach, rise, to, means}.
var ends: Array[Dictionary] = []

var _player: Player
var _prompt: PromptSlip
var _leaving := false


## Every end of every passage, by id.
static func load_ends() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(FILE))["ends"]


## Opens the passages of `level`, if it has any, for `player`.
static func attach(level: Node, player: Player) -> LandPassages:
	if player == null:
		return null
	var all := load_ends()
	var here := all.keys().filter(
		func(id: String) -> bool: return all[id]["land"] == level.scene_file_path
	)
	if here.is_empty():
		return null
	var node := LandPassages.new()
	node.name = "LandPassages"
	node._player = player
	for id: String in here:
		node._add_end(id, all[id])
	level.add_child(node)
	if level.get("field") == null:
		TravellerKit.carry(player)
	return node


## Where Wren stands and looks when she comes out at the end `id`: {land, id, spot, view, means}.
static func arrival(id: String) -> Dictionary:
	var end: Dictionary = load_ends()[id]
	var spot: Array = end["arrive"]
	return {
		"land": end["land"],
		"id": id,
		"spot": Vector3(spot[0], spot[1], spot[2]),
		"view": float(end["view"]),
		"means": end["means"],
	}


## The end `id` leads to: the one she came by when it leads here, else the one in the data.
static func way_back(id: String) -> String:
	var ends_of_all := load_ends()
	if ends_of_all.has(_came_by) and ends_of_all[_came_by]["to"] == id:
		return _came_by
	return ends_of_all[id]["to"]


func _ready() -> void:
	var layer := CanvasLayer.new()
	layer.name = "Screen"
	layer.layer = 5
	add_child(layer)
	_prompt = PromptSlip.new()
	_prompt.name = "Prompt"
	_prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	# Where the doors of the houses have theirs (InteriorVisits).
	_prompt.offset_top = -196.0
	_prompt.offset_bottom = -150.0
	_prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompt.hide()
	layer.add_child(_prompt)


func _process(_delta: float) -> void:
	var id := offered()
	var text := ""
	if id != "":
		text = tr("UI.PASSAGE." + id).format({"key": HintData.key_label(&"interact")})
	if text != _prompt.label.text or _prompt.visible != (text != ""):
		_prompt.write(text)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"interact") and offered() != "":
		get_viewport().set_input_as_handled()
		take(offered())


## The end within reach of Wren, "" if there is none or she cannot leave now: never in a fight.
func offered() -> String:
	if _leaving or not is_instance_valid(_player) or _player.state == Player.State.DEAD:
		return ""
	var best := ""
	var nearest := INF
	for end in ends:
		var off: Vector3 = _player.global_position - end["at"]
		var far := Vector2(off.x, off.z).length()
		if far <= end["reach"] and absf(off.y) <= end["rise"] and far < nearest:
			nearest = far
			best = end["id"]
	return "" if best == "" or _player.is_in_combat() else best


## Leaves by the end `id`: a page of the journey for the road and the boat, a door for a door.
func take(id: String) -> void:
	for end in ends:
		if end["id"] != id:
			continue
		_leaving = true
		var there := arrival(way_back(id))
		_came_by = id
		if end["means"] == "door":
			_play_door()
			LandSwap.through_a_door(get_tree(), there["land"], there["spot"], there["view"])
		else:
			JourneyPage.travel(get_tree(), there)


func _add_end(id: String, entry: Dictionary) -> void:
	var at: Array = entry["at"]
	(
		ends
		. append(
			{
				"id": id,
				"at": Vector3(at[0], at[1], at[2]),
				"reach": float(entry["reach"]),
				"rise": float(entry.get("rise", FLOOR_GAP)),
				"to": entry["to"],
				"means": entry["means"],
			}
		)
	)
	# What shows the way out: the boat, a lit post on the road. [piece, x, y, z, turn].
	for prop: Array in entry.get("props", []):
		var piece: String = prop[0]
		var foot := Vector3(prop[1], prop[2], prop[3])
		SinkProps.add_piece(self, "%s_%s" % [id, piece], piece, foot, prop[4])
		if LampGlow.GLASS.has(piece):
			_light_lamp(foot + LampGlow.glass_offset(piece, prop[4]), LampGlow.GLASS[piece]["half"])


func _light_lamp(at: Vector3, half: Vector2) -> void:
	add_child(LampGlow.create([LampGlow.lamp(at, LAMP_COLOUR, half, 0)] as Array[Dictionary]))
	var light := OmniLight3D.new()
	light.light_color = LAMP_COLOUR
	light.omni_range = LAMP_REACH
	light.distance_fade_enabled = true
	light.position = at
	add_child(light)


## Heard over the dark: the land it was opened in is already gone.
func _play_door() -> void:
	var voice := AudioStreamPlayer.new()
	voice.stream = load(DOOR_SOUND)
	voice.bus = &"SFX"
	get_tree().root.add_child(voice)
	voice.finished.connect(voice.queue_free)
	voice.play()
