## Is it the video memory that slows the harbour down? The same views, drawn as the game draws them
## (FSR 2 at 67%), while pictures that change nothing on the screen fill the memory step by step.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_ballast.tscn
##   -- <folder> <WxH> insieme narrows_noon punti=costi.json
## Only the memory changes between two rows: if the time jumps past a certain step, that step is
## how much room was left. The last row goes back to no ballast, to see whether the time comes back.
extends "res://tools/godot/harbour_today.gd"

const STEPS: Array[int] = [128, 256, 384, 512, 768]
const BACK := "di nuovo senza zavorra"
## Side of a picture of the ballast: RGBA8 without smaller copies, 16 MB each.
const SIDE := 2048
const EACH := 16

var _ballast: CanvasLayer


func _open_level() -> void:
	_upscaler = GraphicsSettings.Upscaler.TEMPORAL
	await super()
	_rebuild(true)
	_whole_scale = QUALITY_SCALE
	_ballast = CanvasLayer.new()
	add_child(_ballast)


func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots if not spots.is_empty() else _standing(KNOWN)


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _done.has(view):
		return
	_done[view] = true
	for lap in LAPS:
		_load_ballast(0)
		await _measure(light, spot, WHOLE)
		for step in STEPS:
			_load_ballast(step)
			await _measure(light, spot, "zavorra %d MB" % step)
		_load_ballast(0)
		await _measure(light, spot, BACK)


## Pictures for `megabytes`, each drawn on two pixels of a corner: what is never drawn could be
## put out of the video memory without any cost, and would prove nothing.
func _load_ballast(megabytes: int) -> void:
	for old in _ballast.get_children():
		_ballast.remove_child(old)
		old.free()
	for i in pictures_for(megabytes):
		var image := Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RGBA8)
		image.fill(Color(0.5, 0.5, 0.5, 0.02))
		var shown := TextureRect.new()
		shown.texture = ImageTexture.create_from_image(image)
		shown.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		shown.size = Vector2(2.0, 2.0)
		shown.position = Vector2(2.0 * i, 0.0)
		_ballast.add_child(shown)


static func pictures_for(megabytes: int) -> int:
	return ceili(float(megabytes) / EACH)
