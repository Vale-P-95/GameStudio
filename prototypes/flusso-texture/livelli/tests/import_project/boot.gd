# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Autoload: the loader must be in place before the main scene is read.
var streamer: TextureStreamer


func _init() -> void:
	if DisplayServer.get_name() == "headless":
		return
	streamer = TextureStreamer.new()
	streamer.tail_side = 128
	streamer.exclude("res://excl*.png")
	streamer.install()
	add_child(streamer)
