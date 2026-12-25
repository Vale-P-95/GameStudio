# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Page file: a 4096-byte header, then records of equal length. One record holds every map of one page,
## so one page needs one read. Offset of a record = 4096 + page_index * record_bytes.
## Write: `VtPageFile.cut([albedo_chain, normal_chain], layout, "/tmp/wall.vtp")`
## Read: `var file := VtPageFile.open("/tmp/wall.vtp"); file.read_page(level, x, y)`

const VtLayout := preload("res://vt_layout.gd")
const VtBlockChain := preload("res://vt_block_chain.gd")

const MAGIC := 0x31505456  # "VTP1"
const HEADER_BYTES := 4096
const BLOCK_BYTES := 16

var size: int
var levels: int
var layout: VtLayout
var maps: int
var _file: FileAccess
var _mutex := Mutex.new()


static func open(path: String) -> RefCounted:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_32() != MAGIC:
		push_error("Not a page file: %s" % path)
		return null
	var result: RefCounted = new()
	result.size = file.get_32()
	result.layout = VtLayout.new(file.get_32(), file.get_32(), file.get_32())
	result.maps = file.get_32()
	result.levels = result.layout.level_count(result.size)
	result._file = file
	return result


func record_bytes() -> int:
	return layout.tile_bytes() * maps


func page_offset(level: int, x: int, y: int) -> int:
	return HEADER_BYTES + VtLayout.page_index(levels, level, x, y) * record_bytes()


## All maps of one page, one after the other, each with its tile mips. Thread-safe.
func read_page(level: int, x: int, y: int) -> PackedByteArray:
	_mutex.lock()
	_file.seek(page_offset(level, x, y))
	var record := _file.get_buffer(record_bytes())
	_mutex.unlock()
	return record


## Cuts the chains into pages. Copies blocks when the layout is aligned, otherwise encodes tiles again
## (Image.compress, only in editor builds). Returns the number of pages.
static func cut(chains: Array, layout_: VtLayout, path: String) -> int:
	var side: int = chains[0].size
	var level_total := layout_.level_count(side)
	var file := FileAccess.open(path, FileAccess.WRITE)
	for value: int in [MAGIC, side, layout_.payload, layout_.border, layout_.mips, chains.size()]:
		file.store_32(value)
	var padding := PackedByteArray()
	padding.resize(HEADER_BYTES - file.get_position())
	file.store_buffer(padding)
	var written := 0
	for level in level_total:
		var pages := VtLayout.pages_per_side(level_total, level)
		for y in pages:
			var bands: Array = []
			for chain: VtBlockChain in chains:
				for mip in layout_.mips:
					bands.append(_read_band(chain, layout_, level, mip, y))
			for x in pages:
				for band: Dictionary in bands:
					file.store_buffer(_tile(band, layout_, x))
				written += 1
	return written


static func _read_band(
	chain: VtBlockChain, layout_: VtLayout, level: int, mip: int, y: int
) -> Dictionary:
	var first_texel := y * (layout_.payload >> mip) - (layout_.border >> mip)
	var first := floori(first_texel / 4.0)
	var last := ceili((first_texel + layout_.tile_side(mip)) / 4.0)
	var rows: Array[PackedByteArray] = []
	for row in range(first, last):
		rows.append(chain.block_row(level + mip, row))
	return {
		rows = rows, mip = mip, format = chain.format, skip_y = first_texel - first * 4,
		side = chain.blocks_per_side(level + mip)
	}


static func _tile(band: Dictionary, layout_: VtLayout, x: int) -> PackedByteArray:
	var mip: int = band.mip
	var first_texel := x * (layout_.payload >> mip) - (layout_.border >> mip)
	var first := floori(first_texel / 4.0)
	var last := ceili((first_texel + layout_.tile_side(mip)) / 4.0)
	var side: int = band.side
	var blocks := PackedByteArray()
	for row: PackedByteArray in band.rows:
		if first >= 0 and last <= side:
			blocks.append_array(row.slice(first * BLOCK_BYTES, last * BLOCK_BYTES))
			continue
		for column in range(first, last):
			var at := posmod(column, side) * BLOCK_BYTES
			blocks.append_array(row.slice(at, at + BLOCK_BYTES))
	var tile := layout_.tile_side(mip)
	if first_texel == first * 4 and band.skip_y == 0 and tile == (last - first) * 4:
		return blocks
	return _encode_again(blocks, last - first, band, first_texel - first * 4, tile)


static func _encode_again(
	blocks: PackedByteArray, side: int, band: Dictionary, skip_x: int, tile: int
) -> PackedByteArray:
	var rows: int = band.rows.size()
	var image := Image.create_from_data(side * 4, rows * 4, false, band.format, blocks)
	image.decompress()
	image = image.get_region(Rect2i(skip_x, band.skip_y, tile, tile))
	var is_normal: bool = band.format == Image.FORMAT_RGTC_RG
	image.compress_from_channels(
		Image.COMPRESS_S3TC if is_normal else Image.COMPRESS_BPTC,
		Image.USED_CHANNELS_RG if is_normal else Image.USED_CHANNELS_RGBA
	)
	return image.get_data()
