## The hand on the stick of a curious player: looks along the way, then around, up and down, always
## the same way for the same frame, so two rounds can be compared. Pure maths, no nodes.
extends RefCounted

## Seconds of each round: ahead, a look to one side and back, ahead, the other side and back.
const AHEAD := 3.0
const SIDEWAYS := 2.6
const WIDEST := 1.95
const PITCH := -0.21
const PITCH_SWING := 0.42
const TURN := 0.05

var time := 0.0
## With `calm` she looks only along the way.
var calm := false

var _base := NAN


## The view for the next tick (1/60 s) on a way of this yaw.
func next(way_yaw: float) -> Dictionary:
	time += 1.0 / 60.0
	_base = way_yaw if is_nan(_base) else lerp_angle(_base, way_yaw, TURN)
	if calm:
		return {"yaw": _base, "pitch": PITCH}
	return {"yaw": _base + side_at(time), "pitch": pitch_at(time)}


## She was moved by hand: the next way is looked at from the start.
func restart() -> void:
	_base = NAN


static func side_at(at: float) -> float:
	var whole := (AHEAD + SIDEWAYS) * 2.0
	var part := fposmod(at, whole)
	var side := 1.0
	if part >= whole * 0.5:
		part -= whole * 0.5
		side = -1.0
	if part < AHEAD:
		return 0.0
	return side * WIDEST * sin((part - AHEAD) / SIDEWAYS * PI) ** 2


static func pitch_at(at: float) -> float:
	return clampf(PITCH + PITCH_SWING * sin(at * 0.9), -0.75, 0.3)
