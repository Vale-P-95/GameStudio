## Numbers for each feedback tier (skill `game-feel`, tier table).
class_name FeedbackTiers
extends Resource

## Camera trauma added per tier (SMALL, MEDIUM, LARGE).
@export var trauma: PackedFloat32Array = [0.15, 0.4, 0.85]
## Hit-stop seconds per tier. Small events never freeze the game.
@export var hitstop: PackedFloat32Array = [0.0, 0.05, 0.12]
## Particles per burst per tier.
@export var particles: PackedInt32Array = [4, 10, 30]


func trauma_for(tier: int) -> float:
	return trauma[clampi(tier, 0, trauma.size() - 1)]


func hitstop_for(tier: int) -> float:
	return hitstop[clampi(tier, 0, hitstop.size() - 1)]


func particles_for(tier: int) -> int:
	return particles[clampi(tier, 0, particles.size() - 1)]
