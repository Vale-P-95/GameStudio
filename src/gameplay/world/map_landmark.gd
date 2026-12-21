## A place that can appear on the map once Wren has a note about it (I-15).
##
## Drop one in a level, give it an `id` and a `kind`; it joins the
## "map_landmark" group so the minimap and the notebook map can find it.
## While unknown it watches for the player: coming within `notice_radius`
## writes it into the map knowledge (GameSession.map unless injected).
class_name MapLandmark
extends Node3D

## Kind of place: chooses the little sketch drawn for it.
enum Kind { SHELTER, GROVE, WATER, STONE, LAIR, BRIDGE }

const GROUP := &"map_landmark"

## Unique id, saved in the map knowledge.
@export var id: StringName
## Sketch drawn on the map.
@export var kind := Kind.STONE
## Map sheet the place belongs to; empty means it needs no sheet.
@export var sheet: StringName = &""
## Horizontal distance (m) at which Wren notes the place.
@export var notice_radius: float = 9.0
## Radius (m) of the sketched patch of land drawn around the place.
@export var reveal_radius: float = 12.0
## Optional tooltip key (tr); the kind's key when empty.
@export var label_key: String = ""

## Where the place is written. Defaults to GameSession.map; set in tests.
var knowledge: MapKnowledge

var _player: Node3D


func _ready() -> void:
	add_to_group(GROUP)
	if knowledge == null and is_inside_tree():
		var session := get_node_or_null("/root/GameSession")
		if session != null:
			knowledge = session.get("map")


func _physics_process(_delta: float) -> void:
	if knowledge == null or id == &"":
		set_physics_process(false)
		return
	if knowledge.is_known(id):
		set_physics_process(false)
		return
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as Node3D
		if _player == null:
			return
	if MapKnowledge.in_reach(global_position, _player.global_position, notice_radius):
		knowledge.note(id)


## Translation key of the optional tooltip.
func tooltip_key() -> String:
	if label_key != "":
		return label_key
	return "UI.MAP.KIND_%s" % Kind.keys()[kind]
