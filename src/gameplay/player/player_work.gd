## Wren with both hands on a machine: she stands still, and the machine says where the bar is.
##
## Split out of `Player`; it drives the player through `p`.
class_name PlayerWork
extends RefCounted

var p: Player
## The bar in her hands, in the world: x runs along it, toward her left.
var bar := Transform3D()
## From the middle of the bar to each hand (m).
var apart := 0.1
## How far round a crank has gone (rad), 0 with the handle on top: her body follows it.
var angle := 0.0
## How much lower she is drawn (m): the movement of the crank has her feet on a step.
var step_down := 0.0
## False until the machine has said where the bar is.
var is_held := false


func _init(player: Player) -> void:
	p = player


## Puts both hands to a machine. False if she is not free to.
func start() -> bool:
	if p.state != Player.State.MOVE or not p.is_on_floor():
		return false
	p.weapon_drawn = false
	is_held = false
	step_down = 0.0
	p._set_state(Player.State.WORK)
	return true


## Lets go of the machine.
func stop() -> void:
	if p.state == Player.State.WORK:
		p._set_state(Player.State.MOVE)


## Called by the machine at every tick: where the bar is, with `along` toward her left.
func hold(middle: Vector3, along: Vector3, hands: float, turned: float) -> void:
	bar = Transform3D(Basis(along, Vector3.UP, along.cross(Vector3.UP)), middle)
	apart = hands
	angle = turned
	is_held = true


## A jump or a dodge lets go.
func process() -> void:
	p.velocity = Vector3(0.0, p.velocity.y, 0.0)
	if p.input.jump_pressed or p.input.dodge_pressed:
		stop()
