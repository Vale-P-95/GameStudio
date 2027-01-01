## Wren keeping low: a switch on top of her walk, not a state of its own, so that falls, hits and
## the camera go on as they do standing.
##
## Low she has a shorter body, and she only gets up where there is room over her head: a switch
## pressed under a beam is remembered and obeyed as soon as she is out. Jumps, dodges, blows and
## the run need her upright, and get her up by themselves where they can.
##
## Split out of `Player`; it drives the player through `p`.
class_name PlayerCrouch
extends RefCounted

## Her shoulders may brush what the body would stop at (share of its radius).
const SNUG := 0.95

var p: Player
## True while her body is the low one.
var is_low := false
## She asked to get up and there was no room.
var wants_up := false


func _init(player: Player) -> void:
	p = player


## Obeys the switch. Called on every tick of the walk, before anything else moves her;
## `on_floor` forgives the short gaps of stairs.
func update(on_floor: bool) -> void:
	if p.input.crouch_pressed:
		if not is_low:
			_go_low(on_floor)
			return
		wants_up = not wants_up
	# Nobody stays folded in a fall, and a run begins by getting up.
	if is_low and (wants_up or not on_floor or _runs()):
		stand()


## Gets her up if there is room over her head. True when she is standing.
func stand() -> bool:
	if not is_low:
		return true
	if not has_room():
		return false
	is_low = false
	wants_up = false
	p.traversal.set_body_height(p._stand_height)
	return true


## True when nothing is in the way of her standing body, over the low one.
func has_room() -> bool:
	var body := p.body_shape.shape as CapsuleShape3D
	var over := CapsuleShape3D.new()
	over.radius = body.radius * SNUG
	over.height = p._stand_height - body.height * 0.5
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = over
	query.collision_mask = p.collision_mask
	query.exclude = [p.get_rid()]
	query.transform.origin = p.global_position + Vector3.UP * (p._stand_height - over.height * 0.5)
	return p.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


func _go_low(on_floor: bool) -> void:
	if not on_floor or p.stats.crouch_height <= 0.0:
		return
	is_low = true
	wants_up = false
	p.traversal.set_body_height(p.stats.crouch_height)


func _runs() -> bool:
	return p.input.sprint and p.input.move.length() > 0.1
