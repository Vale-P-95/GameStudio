## Water depth and the speed it allows (design doc 5.1): pools slow a little, wading
## slows more and forbids sprinting, deep water means swimming.
class_name StillmereWater
extends RefCounted

## Depth under which water is a puddle (m).
const POOL_MAX := 0.4
## Depth under which the player can still wade (m).
const WADE_MAX := 0.9
## Depth from which the player swims (m).
const DEEP_MIN := 1.3
const SCALE_POOL := 0.85
const SCALE_WADE := 0.65
## Swimming speed scale used until the stamina-based swim exists in the player.
const SCALE_DEEP := 0.5


## Speed scale for a water depth in metres (0 or less means dry land).
static func speed_scale(depth: float) -> float:
	if depth <= 0.05:
		return 1.0
	if depth <= POOL_MAX:
		return SCALE_POOL
	if depth <= DEEP_MIN:
		return SCALE_WADE
	return SCALE_DEEP


## True while sprinting is forbidden at this depth.
static func blocks_sprint(depth: float) -> bool:
	return depth > POOL_MAX
