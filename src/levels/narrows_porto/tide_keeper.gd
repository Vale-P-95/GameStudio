## The one that moves the sea of the harbour with the tide. While the hours stand still each light
## has its own water: the great ebb at noon, full water at dusk (data/harbour_tide.json). Until
## Valerio approves it, it stays off in the game and the sea stands where it always stood.
class_name TideKeeper
extends Node

## Hours the sand stays soaked after the sea has left it, and hours before its top is dry again. By
## eye, from true beaches (design/levels/narrows/maree.md).
const SOAKED := 2.5
const DRIES := 4.0

## Whether the tide moves the sea.
var active := false:
	set(value):
		active = value
		_move()

var _sea: HarbourSea
## Where the sea stands without a tide (m).
var _still := 0.0
var _light := ""


func set_up(sea: HarbourSea, light: String) -> void:
	_sea = sea
	_still = sea.level
	_light = light
	_move()


## The light is now `preset`.
func follow(preset: String) -> void:
	_light = preset
	_move()


func _move() -> void:
	if _sea == null:
		return
	var height := HarbourTide.level_for(_light) if active else _still
	# A light without a tide of its own has the sea of always, and sand that no tide left.
	_sea.stood = Vector2(height, height)
	if active and HarbourTide.has_tide(_light):
		_sea.stood = Vector2(HarbourTide.stood(height, SOAKED), HarbourTide.stood(height, DRIES))
	_sea.level = height
