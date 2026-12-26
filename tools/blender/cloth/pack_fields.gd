## Packs the raw fields of field.py into the 3D textures that the cloth shaders read.
## Needs a display or xvfb: a texture saved with --headless comes out empty.
##   godot --path . --rendering-method forward_plus -s res://tools/blender/cloth/pack_fields.gd \
##     -- <folder of the .bin> [res://assets/art/cloth]
extends SceneTree

const GRIDS := {"sheet": Vector2i(24, 24), "banner": Vector2i(12, 32)}
const FRAMES := 96
const BYTES_A_CELL := 8


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[1] if args.size() > 1 else "res://assets/art/cloth"
	for kind: String in GRIDS:
		var grid: Vector2i = GRIDS[kind]
		var slice := grid.x * grid.y * BYTES_A_CELL
		for wind: String in ["breeze", "gust"]:
			var raw := FileAccess.get_file_as_bytes("%s/%s_%s.bin" % [args[0], kind, wind])
			var images: Array[Image] = []
			for i in FRAMES:
				var bytes := raw.slice(i * slice, (i + 1) * slice)
				images.append(
					Image.create_from_data(grid.x, grid.y, false, Image.FORMAT_RGBAH, bytes)
				)
			var field := ImageTexture3D.new()
			field.create(Image.FORMAT_RGBAH, grid.x, grid.y, FRAMES, false, images)
			var path := "%s/cloth_%s_%s.res" % [out, kind, wind]
			var error := ResourceSaver.save(field, path, ResourceSaver.FLAG_COMPRESS)
			print(path, ": ", error_string(error))
	quit()
