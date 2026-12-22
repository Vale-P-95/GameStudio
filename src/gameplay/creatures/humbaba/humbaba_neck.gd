## Ḫumbaba's neck (design/mechanics/incontri-cedar-deep.md section 6,
## "Parti"): a weak point only while he is down after the stomp. A heavy
## blow there is the tale action of the row `king_and_companion`; any hit
## still goes on to his Resolve.
class_name HumbabaNeck
extends Node

@export var humbaba: Humbaba


func can_be_hit() -> bool:
	return humbaba != null and humbaba.neck_open() and humbaba.resolve.can_be_hit()


## Forwards the hit to Resolve; a heavy one is the neck strike.
func apply_damage(info: DamageInfo) -> float:
	if humbaba == null:
		return 0.0
	var heavy := info.heavy
	var removed := humbaba.resolve.apply_damage(info)
	if heavy:
		humbaba.strike_neck()
	return removed
