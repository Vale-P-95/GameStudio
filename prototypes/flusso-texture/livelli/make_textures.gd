# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Writes the 42 test textures (14 materials: 4K BC7 colour, 4K BC5 normal, 2K BC7 ORM; 705 MB) to /tmp.
##
## One 512 px tile per map is really encoded; the 4K chain repeats its blocks, level by level.
## `godot --headless --path livelli -s make_textures.gd`

const FOLDER := "/tmp/flusso-livelli"
const MATERIALS := 14
const TILE := 512


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	for index: int in MATERIALS:
		if FileAccess.file_exists("%s/m%d_orm.ctex" % [FOLDER, index]):
			continue
		var height := _height_tile(index)
		var colour := _colour_tile(height, index)
		_write("%s/m%d_colour.ctex" % [FOLDER, index], colour, 4096, Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_SRGB)
		var normal: Image = height.duplicate()
		normal.convert(Image.FORMAT_RGBA8)
		normal.bump_map_to_normal_map(5.0)
		_write("%s/m%d_normal.ctex" % [FOLDER, index], normal, 4096, Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_NORMAL)
		_write("%s/m%d_orm.ctex" % [FOLDER, index], _orm_tile(height), 2048, Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC)
		print("material ", index)
	quit()


func _height_tile(index: int) -> Image:
	var noise := FastNoiseLite.new()
	noise.seed = 100 + index
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR if index % 2 == 0 else FastNoiseLite.TYPE_SIMPLEX
	noise.frequency = 0.03 + 0.008 * (index % 5)
	noise.fractal_octaves = 5
	return noise.get_seamless_image(TILE, TILE)


func _colour_tile(height: Image, index: int) -> Image:
	var source := height.get_data()
	var low := Color.from_hsv(index / float(MATERIALS), 0.55, 0.18)
	var high := Color.from_hsv(fmod(index / float(MATERIALS) + 0.08, 1.0), 0.3, 0.95)
	var bytes := PackedByteArray()
	bytes.resize(source.size() * 3)
	for i: int in source.size():
		var colour := low.lerp(high, source[i] / 255.0)
		bytes[i * 3] = colour.r8
		bytes[i * 3 + 1] = colour.g8
		bytes[i * 3 + 2] = colour.b8
	return Image.create_from_data(TILE, TILE, false, Image.FORMAT_RGB8, bytes)


func _orm_tile(height: Image) -> Image:
	var source := height.get_data()
	var bytes := PackedByteArray()
	bytes.resize(source.size() * 3)
	for i: int in source.size():
		bytes[i * 3] = 128 + source[i] / 2
		bytes[i * 3 + 1] = 230 - source[i] / 2
	return Image.create_from_data(TILE, TILE, false, Image.FORMAT_RGB8, bytes)


func _write(path: String, tile: Image, side: int, mode: Image.CompressMode, source: Image.CompressSource) -> void:
	tile.generate_mipmaps()
	var repeat := side / TILE
	# Below 4 px a tile is smaller than a block: that end of the chain comes from a real small image.
	var end_side := 4 * repeat
	var small := Image.create_empty(end_side, end_side, false, tile.get_format())
	var tile_small: Image = tile.duplicate()
	tile_small.resize(4, 4, Image.INTERPOLATE_LANCZOS)
	tile_small.clear_mipmaps()
	for y: int in repeat:
		for x: int in repeat:
			small.blit_rect(tile_small, Rect2i(0, 0, 4, 4), Vector2i(x, y) * 4)
	small.generate_mipmaps()
	small.compress(mode, source)
	tile.compress(mode, source)
	var format := tile.get_format()
	var block: int = CtexChain.BLOCK_BYTES[format]
	var encoded := tile.get_data()
	var chain := PackedByteArray()
	var level_side := TILE
	var level := 0
	while level_side > 4:
		var row_bytes := level_side / 4 * block
		var start := tile.get_mipmap_offset(level)
		var band := PackedByteArray()
		for row: int in level_side / 4:
			var line := encoded.slice(start + row * row_bytes, start + (row + 1) * row_bytes)
			for i: int in repeat:
				band.append_array(line)
		for i: int in repeat:
			chain.append_array(band)
		level_side /= 2
		level += 1
	chain.append_array(small.get_data())
	CtexChain.write(path, side, side, format, int(log(side) / log(2) + 0.5) + 1, chain)
