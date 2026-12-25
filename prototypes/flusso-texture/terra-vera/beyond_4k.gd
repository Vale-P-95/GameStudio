# PROTOTYPE - NOT FOR PRODUCTION
## Makes the 8K versions of a 2K rock of the land: the two finer levels are calculated by PageSynth
## (oltre-4k/). beyond_4k.sh puts them on top of the very bytes that the game draws today.
## Args: <folder with rock_albedo.png and rock_normal.png> <out folder>
extends SceneTree

const FINE := 4            # times finer than today
const ROUGHNESS := 230     # of the rock, in 255ths

var _rd: RenderingDevice
var _synth: PageSynth


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var from := args[0]
	_rd = RenderingServer.get_rendering_device()
	_synth = SampleLibrary.synth(_rd)
	var source := PageSynth.Source.new()
	var paint := Image.load_from_file(from + "/rock_albedo.png")
	var side := paint.get_width()
	paint.convert(Image.FORMAT_RGBA8)
	source.albedo = SampleLibrary.upload(_rd, paint, true)
	var bumps := Image.load_from_file(from + "/rock_normal.png")
	bumps.convert(Image.FORMAT_RGBA8)
	source.normal = SampleLibrary.upload(_rd, bumps, false)
	source.surface = SampleLibrary.upload(_rd, _flat(side), false)
	source.material = SampleLibrary.CLASSES.stone
	var paint_blocks := _synth._block_texture(side * FINE, 2, RenderingDevice.DATA_FORMAT_BC7_SRGB_BLOCK)
	var bump_blocks := _synth._block_texture(side * FINE, 2, RenderingDevice.DATA_FORMAT_BC7_UNORM_BLOCK)
	var unused := _synth.make_target(PageSynth.PAGE, 1)
	var started := Time.get_ticks_msec()
	for level: int in [-2, -1]:
		var mip := level + 2
		var pages := (side << -level) / PageSynth.PAGE
		for y in pages:
			for x in pages:
				var at := Vector2i(x, y) * PageSynth.PAGE
				_synth.fill_page(source, level, x, y, unused, Vector2i.ZERO)
				_synth._copy_blocks(_synth._blocks[0], paint_blocks, PageSynth.PAGE, at, mip)
				# The land keeps its normals in BC7 too, so that they swap in place.
				_synth._encode(_synth._out[1], _synth._blocks[1], PageSynth.PAGE, 0)
				_synth._copy_blocks(_synth._blocks[1], bump_blocks, PageSynth.PAGE, at, mip)
			_rd.texture_get_data(_synth._out[0], 0)  # keeps each batch short for software drawing
			print("level %d row %d/%d, %d s" % [level, y + 1, pages, (Time.get_ticks_msec() - started) / 1000])
	FileAccess.open(args[1] + "/rock_albedo.fine", FileAccess.WRITE).store_buffer(_rd.texture_get_data(paint_blocks, 0))
	FileAccess.open(args[1] + "/rock_normal.fine", FileAccess.WRITE).store_buffer(_rd.texture_get_data(bump_blocks, 0))
	quit()


func _flat(side: int) -> Image:
	var image := Image.create_empty(side, side, false, Image.FORMAT_RGBA8)
	image.fill(Color8(ROUGHNESS, 255, 0))
	return image

