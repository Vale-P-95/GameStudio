## The heights of the tide of The Narrows, read from data/harbour_tide.json: the one place where
## they are written. Two true tides added up, the moon's and the sun's: with one another at the
## springs, one against the other at the neaps. A pure function of the hours gone by: nothing to
## save, nothing to keep in step.
class_name HarbourTide
extends RefCounted

const FILE := "res://src/levels/narrows_porto/data/harbour_tide.json"
## Hours after which each of the two comes back.
const MOON_HOURS := 12.4206
const SUN_HOURS := 12.0
## The first high water of the springs: day 0, at dusk.
const FIRST_HIGH := 18.75

## Height of the still sea (m) by name, from the lowest to the highest.
static var levels: Dictionary[String, float] = _read()


static func _read() -> Dictionary[String, float]:
	return levels_of(_written())


static func _written() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(FILE))


## The heights that `tide` (today, middle, moon, sun) gives.
static func levels_of(tide: Dictionary) -> Dictionary[String, float]:
	var middle: float = tide["middle"]
	var moon: float = tide["moon"]
	var sun: float = tide["sun"]
	return {
		"bassa viva": middle - moon - sun,
		"bassa media": middle - moon,
		"oggi": tide["today"],
		"alta media": middle + moon,
		"alta viva": middle + moon + sun,
	}


## Height of the still sea (m), `hours` after the midnight of day 0: day * 24 + time of day.
static func level(hours: float) -> float:
	var tide := _written()
	var since := hours - FIRST_HIGH
	return (
		float(tide["middle"])
		+ float(tide["moon"]) * cos(TAU * since / MOON_HOURS)
		+ float(tide["sun"]) * cos(TAU * since / SUN_HOURS)
	)


static func rising(hours: float) -> bool:
	return level(hours + 0.01) > level(hours)


## Height of the still sea (m) while the hours stand still at the light `preset`, or today's for a
## light that has no tide of its own.
static func level_for(preset: String) -> float:
	return levels[_written()["lights"].get(preset, "oggi")]


## Whether the light `preset` has a tide of its own.
static func has_tide(preset: String) -> bool:
	return (_written()["lights"] as Dictionary).has(preset)


## How high the water stood (m) at the most in the last `back` hours, when the sea is falling from
## the high water of the springs and now stands at `now`: the sand under that height was bare for
## less than `back` hours.
static func stood(now: float, back: float) -> float:
	var half: float = levels["alta viva"] - levels["bassa viva"]
	var gone := acos(clampf((now - levels["bassa viva"]) / half * 2.0 - 1.0, -1.0, 1.0))
	var then := maxf(gone - TAU * back / MOON_HOURS, 0.0)
	return maxf(now, levels["bassa viva"] + half * 0.5 * (1.0 + cos(then)))
