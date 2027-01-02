## What the water does to Wren's body, written by the level: how it carries her and how much of her
## weight it holds up. Nothing on dry ground.
class_name PlayerWater
extends RefCounted

## Speed the water gives her on top of her own (m/s).
var carried := Vector3.ZERO
## Share of her weight it holds up; over 1 it lifts her.
var buoyed := 0.0


## Out of it.
func clear() -> void:
	carried = Vector3.ZERO
	buoyed = 0.0


## Whether her feet on the ground keep her from sinking or rising.
func rests(player: Player) -> bool:
	return player.is_on_floor() and player.velocity.y <= 0.0 and buoyed < 1.0


## What is left of gravity, that `scale` makes harder on the way down.
func weighs(scale: float) -> float:
	return lerpf(scale, 1.0, clampf(buoyed, 0.0, 1.0)) * (1.0 - buoyed)


## Her own steps and the push of the water move her together, but stay apart: what the water gives
## her is not hers to brake.
func slide(player: Player) -> void:
	if carried.is_zero_approx():
		player.move_and_slide()
		return
	var own := player.velocity
	player.velocity += carried
	player.move_and_slide()
	var wall := Vector3.ZERO
	if player.is_on_wall():
		wall = player.get_wall_normal() * Vector3(1.0, 0.0, 1.0)
	if own.dot(wall) < 0.0:
		own = own.slide(wall.normalized())
	player.velocity = Vector3(own.x, player.velocity.y, own.z)
