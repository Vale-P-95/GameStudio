## The window of a measure. The settings of the player choose its size, its frame limit and v-sync
## when the game starts, after the command line: here they are put aside, and never saved.
extends RefCounted


## `size` is written "2560x1440"; empty leaves the window as it is.
static func prepare(window: Window, size: String) -> void:
	Engine.max_fps = 0
	if DisplayServer.get_name() == "headless":
		return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if size == "":
		return
	window.mode = Window.MODE_WINDOWED
	window.size = Vector2i(int(size.get_slice("x", 0)), int(size.get_slice("x", 1)))
	window.move_to_center()
