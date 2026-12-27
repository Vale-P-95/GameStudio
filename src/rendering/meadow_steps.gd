## Joins the grass of a land to who walks on it: Wren and every creature part the blades, and a
## heavy blow of a creature runs through the meadow as a ring of air. See TouchField.
class_name MeadowSteps
extends Node

## Room the feet take around the body (m).
const AROUND_THE_FEET := 0.25
## Radius for a body whose shape is unknown.
const SOME_RADIUS := 0.7
## Blows that shake the camera at least this much move the air.
const HEAVY_SHAKE := 0.3
## Metres the ring runs for each unit of shake, on top of the reach of the blow.
const GUST_BY_SHAKE := 14.0
## Seconds between two looks for creatures that have just come.
const LOOK_EVERY := 0.5

var field := TouchField.new()

var _known: Dictionary[int, bool] = {}
var _next_look := 0.0


## `rings` are the grass rings of the land, `player` may be null (screenshots, tests).
func setup(rings: Array[GrassRing], player: Node3D) -> void:
	field.name = "TouchField"
	add_child(field)
	for ring in rings:
		for material in ring.materials():
			if material.shader.code.contains(TouchField.LIFT_LINE):
				field.dress(material)
	if player != null:
		field.touch(player, radius_of(player))


func _process(delta: float) -> void:
	_next_look -= delta
	if _next_look > 0.0:
		return
	_next_look = LOOK_EVERY
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature != null and not _known.has(creature.get_instance_id()):
			_known[creature.get_instance_id()] = true
			field.touch(creature, radius_of(creature))
			creature.attack_started.connect(_on_attack.bind(creature))


## How wide a body parts the grass: its collision shape and a little room.
static func radius_of(body: Node3D) -> float:
	var holder := body.get_node_or_null("CollisionShape3D") as CollisionShape3D
	if holder == null or holder.shape == null:
		return SOME_RADIUS
	var size := (holder.transform * holder.shape.get_debug_mesh().get_aabb()).size
	return minf(size.x, size.z) * 0.5 + AROUND_THE_FEET


## Metres a blow is felt in the grass, 0 for the light ones.
static func gust_of(attack: AttackData) -> float:
	return attack.reach + attack.shake * GUST_BY_SHAKE if attack.shake >= HEAVY_SHAKE else 0.0


func _on_attack(attack: AttackData, creature: Creature) -> void:
	var run := gust_of(attack)
	if run <= 0.0:
		return
	await get_tree().create_timer(attack.windup + creature.extra_windup, false).timeout
	# The blow may have been broken, or the creature gone, before it landed.
	if is_instance_valid(creature) and creature.current_attack == attack:
		field.gust(creature.global_position, run, attack.shake * 2.0)
