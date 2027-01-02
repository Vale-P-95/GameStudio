## The heights of the tide of The Narrows, read from data/harbour_tide.json: the one place where
## they are written. Two true tides added up, the moon's and the sun's: with one another at the
## springs, one against the other at the neaps.
class_name HarbourTide
extends RefCounted

const FILE := "res://src/levels/narrows_porto/data/harbour_tide.json"

## Height of the still sea (m) by name, from the lowest to the highest.
static var levels: Dictionary[String, float] = _read()


static func _read() -> Dictionary[String, float]:
	return levels_of(JSON.parse_string(FileAccess.get_file_as_string(FILE)))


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
