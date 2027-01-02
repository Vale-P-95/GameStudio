## What the harbour gains if nine pines give way to seven other trees, measured as harbour_lighter
## does, in the same two views.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_nine_pines.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk]
extends "res://tools/godot/harbour_lighter.gd"

const SWAP := "i nove pini (sette alberi al loro posto)"
const FELL := "i nove pini (niente al loro posto)"

var _nine: NinePines


func _find_voices() -> void:
	super()
	_nine = NinePines.new(_level)
	if _nine.found != NinePines.PINES.size():
		_fail("trovati %d pini su %d" % [_nine.found, NinePines.PINES.size()])
	for title: String in _voices.keys():
		if title != PINES:
			_voices.erase(title)
	_say(SWAP, [[_nine, &"swapped", true]])
	_say(FELL, [[_nine, &"felled", true]])
