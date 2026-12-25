## Damped spring that hangs on a moving target and answers only to its changes of
## velocity: at constant speed or constant spin the offset dies out, so a running
## body does not drag its flesh behind it, but every start, stop, turn and blow
## makes it swing. Solved exactly, so it is stable at any frame rate.
class_name PoseSpring
extends RefCounted

var offset := Vector3.ZERO
var velocity := Vector3.ZERO


## The target changed its velocity by [param change]: the offset keeps the old one.
func kick(change: Vector3) -> void:
	velocity -= change


## Free damped swing for [param delta] seconds. [param damping] is the damping
## ratio, below 1 it overshoots (that is the jiggle).
func step(delta: float, frequency: float, damping: float) -> void:
	var omega := TAU * frequency
	var zeta := clampf(damping, 0.01, 0.999)
	var omega_d := omega * sqrt(1.0 - zeta * zeta)
	var decay := exp(-zeta * omega * delta)
	var c := cos(omega_d * delta)
	var s := sin(omega_d * delta)
	var x := offset
	var v := velocity
	var b := (v + x * zeta * omega) / omega_d
	offset = (x * c + b * s) * decay
	velocity = ((v * c) - (x * omega + v * zeta) * (omega / omega_d) * s) * decay


func limit(max_offset: float) -> void:
	if offset.length() > max_offset:
		offset = offset.limit_length(max_offset)
		velocity *= 0.5


func reset() -> void:
	offset = Vector3.ZERO
	velocity = Vector3.ZERO
