## Numbers for each feedback tier (skill `game-feel`, tier table).
class_name FeedbackTiers
extends Resource

## Camera trauma added per tier (SMALL, MEDIUM, LARGE).
@export var trauma: PackedFloat32Array = [0.15, 0.4, 0.85]
## Hit-stop seconds per tier. Small events never freeze the game.
@export var hitstop: PackedFloat32Array = [0.0, 0.05, 0.12]
## Particles per burst per tier.
@export var particles: PackedInt32Array = [4, 10, 30]
## Controller rumble per tier (I-161): the light motor, the heavy motor and
## how long, in seconds.
@export var rumble_weak: PackedFloat32Array = [0.25, 0.4, 0.6]
@export var rumble_strong: PackedFloat32Array = [0.0, 0.35, 0.9]
@export var rumble_time: PackedFloat32Array = [0.08, 0.14, 0.3]


func trauma_for(tier: int) -> float:
	return trauma[clampi(tier, 0, trauma.size() - 1)]


func hitstop_for(tier: int) -> float:
	return hitstop[clampi(tier, 0, hitstop.size() - 1)]


func particles_for(tier: int) -> int:
	return particles[clampi(tier, 0, particles.size() - 1)]


## Weak motor, strong motor and seconds for `tier`, as (x, y, z).
func rumble_for(tier: int) -> Vector3:
	var i := clampi(tier, 0, rumble_time.size() - 1)
	return Vector3(rumble_weak[i], rumble_strong[i], rumble_time[i])
