class_name FloeCamps
extends Node3D
## The four far camps of the Floe on Wren's map: each one is noted when she reaches it, and the
## fire tower of the beacon, once climbed, writes all of them down at a glance.

## Camp id, place on the ground (x, z) and how close (m) she has to come.
const CAMPS: Array[Array] = [
	[&"floe_camp_spring", Vector2(18.0, -90.0), 12.0],
	[&"floe_camp_seal", Vector2(-56.0, -62.0), 14.0],
	[&"floe_camp_ship", Vector2(-28.0, 226.0), 20.0],
	[&"floe_camp_beacon", Vector2(146.0, 118.0), 14.0],
]
const BEACON := Vector2(146.0, 118.0)
## Reach of the beacon's terrace (m) and how high above the ground at its foot it starts.
const TERRACE_REACH := 9.0
const TERRACE_HEIGHT := 3.5

## Where the places are written. Defaults to GameSession.map; set in tests.
var knowledge: MapKnowledge

var _ground: Callable
var _player: Node3D


## `ground` answers the terrain height at (x, z).
func setup(ground: Callable) -> void:
	_ground = ground
	for camp: Array in CAMPS:
		var at: Vector2 = camp[1]
		var mark := MapLandmark.new()
		mark.name = String(camp[0])
		mark.id = camp[0]
		mark.kind = MapLandmark.Kind.SHELTER
		mark.notice_radius = camp[2]
		mark.knowledge = knowledge
		mark.position = Vector3(at.x, ground.call(at.x, at.y), at.y)
		add_child(mark)


## True if `at` is up on the terrace of the beacon.
func on_terrace(at: Vector3) -> bool:
	if Vector2(at.x, at.z).distance_to(BEACON) > TERRACE_REACH:
		return false
	return at.y >= float(_ground.call(BEACON.x, BEACON.y)) + TERRACE_HEIGHT


## Writes every camp on the map if Wren stands at `at` on the beacon.
func look_from(at: Vector3) -> void:
	if knowledge == null or not on_terrace(at):
		return
	for camp: Array in CAMPS:
		knowledge.note(camp[0])


func _ready() -> void:
	if knowledge == null:
		var session := get_node_or_null("/root/GameSession")
		if session != null:
			knowledge = session.get("map")


func _physics_process(_delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as Node3D
		if _player == null:
			return
	look_from(_player.global_position)
