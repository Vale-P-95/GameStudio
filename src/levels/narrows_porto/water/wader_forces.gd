## What the water does to Wren: it takes weight off her feet, holds her legs back, pushes and pulls
## with every wave, and where she no longer touches it floats her. Her feet stand fast as long as
## they grip: the deeper she is, the less she weighs on them and the sooner a wave moves her.
##
## It writes `PlayerWater.carried` and `buoyed`, and her speed; the sums are here, without
## the scene, so that they can be tried by themselves.
class_name WaderForces
extends RefCounted

const WATER := FloatingHull.WATER
const GRAVITY := FloatingHull.GRAVITY
## Her height, her weight with what she wears (kg) and her density with air in her lungs.
const TALL := 1.7
const MASS := 62.0
const DENSITY := 0.97
## Width of her legs and of her body against the water (m), and where one becomes the other (m).
const LEGS := 0.24
const BODY := 0.38
const HIPS := 0.85
const DRAG := 1.0
## Grip of wet soles on sand, standing and with one foot up.
const GRIP := 0.55
const STEPPING := 0.6
## Most she pushes with her legs (N), and with her arms and legs where she swims.
const LEGS_PUSH := 260.0
const SWIM_PUSH := 75.0
## How much faster she goes than those sums say, for the sake of play: 1 is the true pace.
const EASE := 1.55
## How much of the water around her goes along with her.
const ADDED := 0.6
## With less than this share of her weight on her feet they only brush the bed.
const TOUCHES := 0.06
## Friction of slow water on a floating body going up and down (1/s).
const BOB := 1.6

## Speed the water gives her on top of her own steps (m/s).
var carried := Vector3.ZERO
## Share of her weight the water holds up; over 1 it lifts her.
var buoyed := 0.0
## Most she can go through the water by herself (m/s).
var fastest := INF
## Hardest the water pushes her now (N).
var force := 0.0

var _flow := Vector3.INF


## Side of her body against the water (m²) with `depth` of it (m).
static func side_at(depth: float) -> float:
	var wet := clampf(depth, 0.0, TALL)
	return minf(wet, HIPS) * LEGS + maxf(wet - HIPS, 0.0) * BODY


## Share of her weight that `depth` (m) of water holds up. Legs are thinner than the rest.
static func buoyed_at(depth: float) -> float:
	var wet := clampf(depth, 0.0, TALL)
	var legs := 0.36 * minf(wet, HIPS) / HIPS
	return (legs + 0.64 * maxf(wet - HIPS, 0.0) / (TALL - HIPS)) / DENSITY


## Most she goes (m/s): where the water holds her back as hard as she can push, times `EASE`.
static func fastest_at(depth: float, on_feet: bool) -> float:
	var side := side_at(depth)
	if side < 0.001:
		return INF
	var push := SWIM_PUSH
	if on_feet:
		push = maxf(minf(LEGS_PUSH, grip_at(depth)), SWIM_PUSH)
	return EASE * sqrt(2.0 * push / (WATER * DRAG * side))


## What her feet hold (N).
static func grip_at(depth: float, walking := false) -> float:
	var weighs := maxf(1.0 - buoyed_at(depth), 0.0) * MASS * GRAVITY
	return weighs * GRIP * (STEPPING if walking else 1.0)


## One step: `depth` of water on her feet (m), the water around her runs at `flow` (m/s), she goes
## at `own` by her own legs.
func step(depth: float, flow: Vector3, own: Vector3, on_floor: bool, delta: float) -> void:
	buoyed = buoyed_at(depth)
	if depth <= HarbourSea.FILM:
		# Out of it, what was left of the push goes as her feet take hold.
		_flow = Vector3.INF
		force = 0.0
		fastest = INF
		var slows := GRIP * GRAVITY * delta if on_floor else 0.0
		carried = carried.move_toward(Vector3.ZERO, slows)
		carried.y = 0.0
		return
	var stands := on_floor and 1.0 - buoyed > TOUCHES
	fastest = fastest_at(depth, stands)
	var level := Vector3(flow.x, 0.0, flow.z)
	var gains := (level - _flow) / delta if _flow.is_finite() else Vector3.ZERO
	_flow = level
	var wet := buoyed * DENSITY
	var heavy := MASS * (1.0 + ADDED * wet)
	# Her own speed is already what is left of her push once still water has had its part: here only
	# what the water adds to that by moving.
	var walks := Vector3(own.x, 0.0, own.z)
	var drag := 0.5 * WATER * DRAG * side_at(depth)
	var through := level - carried - walks
	var pushed := drag * (through * through.length() + walks * walks.length())
	pushed += gains.limit_length(6.0) * MASS * wet * (1.0 + ADDED)
	force = pushed.length()
	var hold := grip_at(depth, walks.length() > 0.3) if stands else 0.0
	# Drag is stiff: no step may take her past the speed of the water.
	var eased := 1.0 / (1.0 + 2.0 * drag * through.length() / heavy * delta)
	carried += pushed / heavy * eased * delta
	carried = carried.move_toward(Vector3.ZERO, hold / heavy * delta)
	carried = carried.limit_length(maxf(level.length(), 0.3) * 1.1)


## Her speed up or down (m/s) after the water has had its part, where she floats.
func bob(up: float, depth: float, rising: float, delta: float) -> float:
	var wet := clampf(depth / TALL, 0.0, 1.0)
	var against := rising - up
	return up + against * (1.0 - exp(-(BOB + 2.5 * absf(against)) * wet * delta))
