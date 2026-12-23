## Global signal bus (autoload "Events").
##
## Only signals that cross system boundaries live here: combat results,
## Bestiary progress, save/load. Signals local to one scene (a health bar
## listening to its own HealthComponent) stay on the emitting node.
## Emit with `Events.<signal>.emit(...)`; never store state here.
extends Node

## A hit was applied. `info` carries attacker, target, amount and flags.
@warning_ignore("unused_signal")
signal hit_landed(info: DamageInfo)

## A creature that beat Wren for the first time ran back to its lair
## instead of standing over her (I-92, I-33).
## A creature was seen for the first time: it has a new page.
@warning_ignore("unused_signal")
signal creature_sighted(creature_id: StringName)

@warning_ignore("unused_signal")
signal creature_fled(creature_id: StringName)

## The player's Ink (health) reached zero.
@warning_ignore("unused_signal")
signal actor_died(actor: Node)

## A creature's Resolve reached zero: it stops resisting and the formula
## can be spoken. Creatures never die.
@warning_ignore("unused_signal")
signal creature_yielded(creature_id: StringName)

## A creature's posture broke: stunned, every hit counts double.
@warning_ignore("unused_signal")
signal creature_stunned(creature_id: StringName)

## A creature went back onto its page.
@warning_ignore("unused_signal")
signal creature_catalogued(creature_id: StringName)

## The player discovered a line of a creature's page (tracks, smell, ...).
@warning_ignore("unused_signal")
signal page_line_unlocked(creature_id: StringName, line_id: StringName)

## A Passage (power) became available to the player.
@warning_ignore("unused_signal")
signal passage_granted(passage_id: StringName)

## Request for screen feedback: camera shake trauma (0..1) and hit-stop seconds.
@warning_ignore("unused_signal")
signal feedback_requested(trauma: float, hitstop: float)

## Something can be done here: `text` is the line to show ("" hides it).
@warning_ignore("unused_signal")
signal action_prompt_changed(text: String)

## A short line for the margin of the page (a pick-up, a full pouch).
@warning_ignore("unused_signal")
signal margin_note_requested(text: String)

## A tiered feedback bundle (Feedback.Tier) at a world position. Fire it with
## `Feedback.emit()`; `hitstop` < 0 means "use the tier's value".
@warning_ignore("unused_signal")
signal feedback_event(tier: int, position: Vector3, kind: StringName, hitstop: float)

## The player's lock-on target changed. `target` is null when lock-on ends.
@warning_ignore("unused_signal")
signal lock_on_changed(target: Node3D)

## The game was written to or read from a save slot.
@warning_ignore("unused_signal")
signal game_saved(slot: int)
@warning_ignore("unused_signal")
signal game_loaded(slot: int)
