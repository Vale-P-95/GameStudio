## The tide of The Narrows, as a pure function of the hours gone by: nothing to save, nothing to
## keep in step. Two true tides added up: the moon's comes back every 12.42 hours, the sun's every
## 12. Together they make the springs, one against the other the neaps, about seven days apart.
## MOON and SUN are the M2 and S2 measured at Lymington, on the strait behind the Isle of Wight.
class_name Tide

const MIDDLE := -0.4
const MOON := 0.822
const SUN := 0.245
const MOON_HOURS := 12.4206
const SUN_HOURS := 12.0
## The first high water of the springs: day 0, at dusk.
const FIRST_HIGH := 18.75


## Height of the still sea (m), `hours` after the midnight of day 0: day * 24 + time_of_day.
static func level(hours: float) -> float:
	var since := hours - FIRST_HIGH
	return MIDDLE + MOON * cos(TAU * since / MOON_HOURS) + SUN * cos(TAU * since / SUN_HOURS)


static func rising(hours: float) -> bool:
	return level(hours + 0.01) > level(hours)
