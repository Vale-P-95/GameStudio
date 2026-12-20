## Flow: Wren's ink moving while fighting well (design section 3).
## Grows with parries, close dodges and hits; spent by Technique Passages.
class_name FlowComponent
extends Node

signal changed(current: float, maximum: float)

@export var max_flow: float = 100.0

var current := 0.0


func add(amount: float) -> void:
	current = clampf(current + amount, 0.0, max_flow)
	changed.emit(current, max_flow)


## Spends `amount` if there is enough. Returns false otherwise.
func spend(amount: float) -> bool:
	if current < amount:
		return false
	add(-amount)
	return true


func ratio() -> float:
	return current / max_flow if max_flow > 0.0 else 0.0
