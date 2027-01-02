## Where nine pines would give way to other trees: each place today and as it would be, from behind
## Wren, drawn as a new game draws it. Made for a machine without a graphics card.
##
##   godot --path . res://tools/godot/nine_pines_shots.tscn -- <folder> foto [WxH]
##   [narrows_noon] [narrows_dusk] [viste=promontorio,prato,orti,pineta]
extends "res://tools/godot/harbour_weigh.gd"

## As VIEWS of harbour_weigh.
const PLACES: Dictionary[String, Vector4] = {
	"promontorio": Vector4(-19.5, 23.1, -52.6, 1.35),
	"prato": Vector4(54.0, 34.5, -63.0, 1.45),
	"orti": Vector4(38.5, 18.9, -25.5, -1.1),
	"pineta": Vector4(79.8, 24.0, -60.0, PI / 2.0),
}
## FSR 2 keeps a ghost of what is gone for about this many frames, and FRAMES more.
const CLEAR := 18

var _nine: NinePines


func _place_of(view: String) -> Vector4:
	return PLACES[view]


func _take(_spot: Vector4, title: String, _steps: int) -> void:
	for i in 10:
		await get_tree().process_frame
	for asking in get_tree().root.find_children("*", "PresetScreen", true, false):
		asking.queue_free()
	get_tree().paused = false
	if _nine == null:
		_nine = NinePines.new(_level)
		print("PINI|trovati %d" % _nine.found)
	await get_tree().create_timer(SETTLE).timeout
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await RenderingServer.frame_post_draw
	Engine.time_scale = 0.0
	for now: bool in [false, true]:
		_nine.swapped = now
		for i in CLEAR if now else FRAMES:
			await RenderingServer.frame_post_draw
		await _shoot(title + ("_dopo" if now else "_prima"), TECHNIQUES)
	_nine.swapped = false
	Engine.time_scale = 1.0
	RenderingServer.render_loop_enabled = false
