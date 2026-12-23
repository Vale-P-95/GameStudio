## The mapinguari's navel (design/mechanics/incontri-comuni.md section 6): bare only while he
## howls. A heavy blow there is the tale action of the row `navel`; a light one just hurts.
class_name MapinguariNavel
extends Node

@export var mapinguari: Mapinguari


func can_be_hit() -> bool:
	return mapinguari != null and mapinguari.navel_open() and mapinguari.resolve.can_be_hit()


## Forwards the hit to Resolve; a heavy one is the navel strike.
func apply_damage(info: DamageInfo) -> float:
	if mapinguari == null:
		return 0.0
	var heavy := info.heavy
	var removed := mapinguari.resolve.apply_damage(info)
	if heavy:
		mapinguari.strike_navel()
	return removed
