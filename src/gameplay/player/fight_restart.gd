## Where Wren gets back up after losing a fight (I-158): the last safe ground
## she stood on before the creature noticed her, not the land's entrance.
class_name FightRestart
extends RefCounted

## Seconds between two remembered spots. The spot used is one or two samples
## old, so it sits a few steps back from where the fight began.
const SAMPLE_TIME := 1.0

var _spots: Array[Transform3D] = []
var _sample_left := 0.0
var _fighting := false
var _has_point := false
var _point := Transform3D.IDENTITY


## Call every physics frame while Wren is alive. `safe` is true when she
## stands on the ground, free to act.
func track(at: Transform3D, safe: bool, fighting: bool, delta: float) -> void:
	if fighting and not _fighting:
		_has_point = not _spots.is_empty()
		if _has_point:
			_point = _spots[0]
	_fighting = fighting
	_sample_left = maxf(_sample_left - delta, 0.0)
	if fighting or not safe or _sample_left > 0.0:
		return
	_sample_left = SAMPLE_TIME
	_spots.append(at)
	if _spots.size() > 2:
		_spots.remove_at(0)


## The restart spot if she fell during a fight, `fallback` otherwise.
func point_or(fallback: Transform3D) -> Transform3D:
	return _point if _fighting and _has_point else fallback
