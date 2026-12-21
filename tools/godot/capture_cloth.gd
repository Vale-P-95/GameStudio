## Captures Wren's mantles in motion, to check the cloth springs (ClothRig).
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/capture_cloth.tscn -- <out.png>
## For each mantle outfit (water, fever, cold) plays the pole spin, which lifts
## both arms, and grabs three moments of it into one sheet, then quits.
extends "res://tools/godot/render_wren_looks.gd"

const CLIP := &"Pole_Spin"
const OUTFIT_ROWS := ["water", "fever", "cold"]
const GRAB_FRAMES := [8, 16, 24]
const CELL := Vector2i(400, 500)


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://cloth.png"
	_build_stage()
	var sheet := Image.create(
		CELL.x * GRAB_FRAMES.size(), CELL.y * OUTFIT_ROWS.size(), false, Image.FORMAT_RGB8
	)
	for row in OUTFIT_ROWS.size():
		var look: Dictionary = LOOKS[1].duplicate()
		look.outfit = OUTFIT_ROWS[row]
		_dress(look)
		_turntable.rotation_degrees.y = 35.0
		_anim.play(CLIP)
		_anim.seek(0.0, true)
		var frame := 0
		for col in GRAB_FRAMES.size():
			while frame < GRAB_FRAMES[col]:
				_anim.advance(1.0 / 30.0)
				await RenderingServer.frame_post_draw
				frame += 1
			var shot := _viewport.get_texture().get_image()
			shot.convert(Image.FORMAT_RGB8)
			shot.resize(CELL.x, CELL.y, Image.INTERPOLATE_BILINEAR)
			sheet.blit_rect(shot, Rect2i(Vector2i.ZERO, CELL), Vector2i(col * CELL.x, row * CELL.y))
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()
