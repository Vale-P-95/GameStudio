## A ladder Wren can climb: the line of its rungs from the foot to the height of the deck it
## serves, in world space. PlayerTraversal does the climbing.
class_name KitLadder
extends Node3D

const GROUP := &"kit_ladder"
## Distance of Wren's middle from the rungs, on the climbing side (m).
const STAND_OFF := 0.38
## Widest gap from the rungs at which walking towards them takes hold (m).
const GRAB_REACH := 0.75
## How squarely Wren has to walk at the ladder to take hold (cosine).
const GRAB_AIM := 0.6

## Lowest rung and the point of the ladder level with the deck.
var foot := Vector3.ZERO
var top := Vector3.ZERO
## Flat direction from the ladder towards the climber.
var normal := Vector3.BACK
## Where Wren stands after stepping off at the top.
var exit := Vector3.ZERO


## The point of the rungs at [param height] (world), clamped to the ladder.
func point_at(height: float) -> Vector3:
	var t := clampf(inverse_lerp(foot.y, top.y, height), 0.0, 1.0)
	return foot.lerp(top, t)


## Where Wren's feet are while holding at [param height].
func hold_at(height: float) -> Vector3:
	return point_at(height) + normal * STAND_OFF


## True when [param feet], walking along [param dir], take hold from below.
func grabbed_from_below(feet: Vector3, dir: Vector3) -> bool:
	# Some ladders hang over the deck below: their first rung is within reach, not on it.
	if feet.y < foot.y - 1.35 or feet.y > top.y - 0.8:
		return false
	var away := feet - point_at(feet.y)
	away.y = 0.0
	if away.dot(normal) < 0.0 or away.length() > GRAB_REACH:
		return false
	return dir.normalized().dot(-normal) > GRAB_AIM


## True when [param feet], walking along [param dir] on the deck, step down onto it.
func grabbed_from_above(feet: Vector3, dir: Vector3) -> bool:
	if absf(feet.y - top.y) > 0.5:
		return false
	var away := Vector2(feet.x - top.x, feet.z - top.z)
	var inside := away.dot(Vector2(normal.x, normal.z)) <= 0.1
	return inside and away.length() <= GRAB_REACH and dir.normalized().dot(normal) > GRAB_AIM
