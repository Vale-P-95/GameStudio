## The finish of a land in the open: the light of the sky that knows what covers it (SkyShade) and
## the painted ground kept in memory (GroundMemory), which pays for it. They go on and off together
## with the quality of the picture.
##
## Usage: add the node when the land is complete, then call `setup`.
class_name LandFinish
extends Node

var _sky: WorldEnvironment
var _terrain: Terrain3D
var _memory: GroundMemory
var _shown := false


## `high` is whether the picture is drawn at more than low quality.
func setup(sky: WorldEnvironment, terrain: Terrain3D, high: bool) -> void:
	_sky = sky
	_terrain = terrain
	_memory = GroundMemory.new()
	_memory.name = "GroundMemory"
	add_child(_memory)
	set_shown(high)


## Whether the finish is on.
func is_shown() -> bool:
	return _shown


func set_shown(on: bool) -> void:
	if on == _shown or _sky == null:
		return
	_shown = on
	SkyShade.apply(_sky, SkyShade.new() if on else null)
	if on:
		_memory.keep(_terrain)
	else:
		_memory.forget()
