## One call per game event for proportional juice (skill `game-feel`).
##
## `Feedback.emit(Feedback.Tier.MEDIUM, position)` asks the level's
## CombatFeedback for that tier's bundle: camera trauma, hit-stop and a
## particle burst. Tiers keep the whole game in proportion: a footstep
## never shakes like a broken part.
class_name Feedback
extends RefCounted

enum Tier { SMALL, MEDIUM, LARGE }

## Burst looks: ink for combat, dust for feet and landings.
const INK := &"ink"
const DUST := &"dust"


## Fires the bundle for `tier` at `position`. `hitstop` overrides the
## tier's hit-stop when >= 0 (an attack's own value).
static func emit(tier: Tier, position: Vector3, kind: StringName = INK, hitstop := -1.0) -> void:
	Events.feedback_event.emit(tier, position, kind, hitstop)
