# PROTOTYPE - NOT FOR PRODUCTION
## Pictures of AirFraction on the test valley.
## ./scatto.sh frazione/foto.gd -- [views] [scale=2] [samples=12] [ref] [off] [msaa] [move=VIEW]
## `ref` = 512 lookups per full pixel, no history: the picture to measure the others against.
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Air := preload("res://frazione/air_fraction.gd")
const OUT := "res://frazione/out/"
## Weather of each view; what is not named keeps the default of AirFraction.
const WEATHER := {
	# Seen from above: the air begins past the near slope, so its blacks stay black.
	"valle": {"start": 60.0},
	"creste": {"start": 40.0},
	# A damp morning under the trees: the mist lies at the height of the wood, not of the valley.
	"bosco": {"y_ref": 9.0, "low_density": 0.024},
	# A dusty room: air from the eye on, small eddies, dim ambient, no flat-layer sun dimming.
	"casa":
	{
		"low_density": 0.16,
		"start": 0.2,
		"sun_fade": 0.0,
		"noise_period": 0.7,
		"lit_tint": Color(0.035, 0.032, 0.03),
		"shade_tint": Color(0.008, 0.014, 0.03),
	},
}


func _initialize() -> void:
	var views := PackedStringArray()
	var options := {"scale": 2, "samples": 12, "frames": 24}
	var flags := PackedStringArray()
	var move := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("move="):
			move = arg.trim_prefix("move=")
		elif "=" in arg:
			options[arg.get_slice("=", 0)] = arg.get_slice("=", 1).to_float()
		elif WEATHER.has(arg):
			views.append(arg)
		else:
			flags.append(arg)
	var land := Valle.build(root, views[0] if not views.is_empty() else "valle")
	if "msaa" in flags:
		root.msaa_3d = Viewport.MSAA_4X
	var air := Air.new()
	air.scale = options.scale
	air.samples = options.samples
	var tag := "s%d_n%d" % [air.scale, air.samples]
	if "ref" in flags:
		air.scale = 1
		air.samples = 512
		air.new_weight = 1.0
		options.frames = 4
		tag = "ref"
	if "msaa" in flags:
		tag += "_msaa"
	if "off" not in flags:
		air.attach((land.world as WorldEnvironment).compositor, land.sun)
	else:
		tag = "senza"
	if move != "":
		_weather(air, move, options)
		await _walk(land, air, move, tag)
	for view in views:
		Valle.look(land, view)
		_weather(air, view, options)
		air.cut()
		await Valle.shoot(root, OUT + "%s_%s.png" % [view, tag], options.frames)
		print(view, " ", tag, " bytes ", air.bytes_for(root.size))
	quit()


## Walks sideways while turning, one saved picture every 6 frames, the last one with and without
## history of its own settled, to see trails.
func _walk(land: Dictionary, air: Air, view: String, tag: String) -> void:
	Valle.look(land, view)
	var camera: Camera3D = land.camera
	var home := camera.transform
	var sheet := Image.create(1280, 720, false, Image.FORMAT_RGB8)
	for i in 36:
		camera.transform = home.translated_local(Vector3(i * 0.12, 0, -i * 0.05))
		camera.rotate_y(deg_to_rad(i * -0.25))
		air.time = i / 30.0
		await RenderingServer.frame_post_draw
		if i % 9 == 8:
			var shot := root.get_texture().get_image()
			shot.convert(Image.FORMAT_RGB8)
			var cell := i / 9
			sheet.blit_rect(
				shot, Rect2i(0, 0, 640, 360), Vector2i(cell % 2, cell / 2) * Vector2i(640, 360)
			)
			if i == 35:
				shot.save_png(OUT + "moto_%s_%s_fine.png" % [view, tag])
	await Valle.shoot(root, OUT + "moto_%s_%s_ferma.png" % [view, tag], 24)
	sheet.save_png(OUT + "moto_%s_%s.png" % [view, tag])


## Defaults first, then the weather of the view, then what the command line asked for.
func _weather(air: Air, view: String, options: Dictionary) -> void:
	var plain := Air.new()
	for name: String in [
		"low_density", "start", "noise_period", "lit_tint", "shade_tint", "y_ref", "sun_fade"
	]:
		air.set(name, (WEATHER[view] as Dictionary).get(name, plain.get(name)))
	for key: String in options:
		if key not in ["scale", "samples", "frames"]:
			air.set(key, options[key])
