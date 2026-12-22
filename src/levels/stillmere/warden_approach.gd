## The Warden is announced by silence (I-10): over the last metres toward
## its arena the land's music and ambience draw back. The fight itself has
## its own sound, so the hush ends once the creature is back on its page.
class_name WardenApproach
extends Node

## Wren crossed into the Warden's reach (not sent again until she leaves it).
signal entered(player: Node3D)

@export var creature_id: StringName = &"tarantasio"
## Metres over which the sound draws back.
@export var fade_distance: float = 80.0

## Centre of the arena and its half axes, on the ground plane.
var centre := Vector2.ZERO
var radii := Vector2.ONE
var _inside := false


## How hushed the land is at `position`: 0 far away, 1 at the arena edge.
static func closeness(
	position: Vector2, arena_centre: Vector2, arena_radii: Vector2, fade: float
) -> float:
	var offset := position - arena_centre
	if offset.is_zero_approx():
		return 1.0
	# Distance to the ellipse along the line to its centre.
	var reach := 1.0 / (offset / arena_radii).length()
	var outside := offset.length() * (1.0 - reach)
	return clampf(1.0 - outside / fade, 0.0, 1.0)


func _process(_delta: float) -> void:
	var player := get_tree().get_first_node_in_group(&"player") as Node3D
	if player == null:
		return
	var amount := 0.0
	if GameSession.bestiary.state_of(creature_id) < Bestiary.State.CATALOGUED:
		var at := Vector2(player.global_position.x, player.global_position.z)
		amount = closeness(at, centre, radii, fade_distance)
	if amount > 0.0 and not _inside:
		entered.emit(player)
	_inside = amount > 0.0
	get_tree().call_group(CreatureVoice.HUSH_GROUP, &"set_approach", amount)
