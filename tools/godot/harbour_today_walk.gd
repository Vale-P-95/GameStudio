## harbour_walk on the harbour as it is played today (narrows_zone.tscn), with the picture of a new
## game: FSR 2 at 67%. Every route is walked three times.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_today_walk.tscn -- <folder> [WxH]
extends "res://tools/godot/harbour_walk.gd"

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"


func _open_level() -> void:
	_scene = ZONE
	_upscaler = GraphicsSettings.Upscaler.TEMPORAL
	_passes.append("terzo")
	await super()
	_rebuild(true)
	_whole_scale = QUALITY_SCALE
