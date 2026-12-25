# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## A BC7 or BC5 mip chain read by rows of blocks, from an Image or from a raw file on disk.
## The file version never loads the whole chain. One instance per thread.

const BLOCK_BYTES := 16

var size: int
var format: Image.Format
var _bytes := PackedByteArray()
var _file: FileAccess


## `image` must be square, compressed as BPTC_RGBA or RGTC_RG and have mipmaps.
static func from_image(image: Image) -> RefCounted:
	var chain: RefCounted = new()
	chain.size = image.get_width()
	chain.format = image.get_format()
	chain._bytes = image.get_data()
	return chain


static func from_file(path: String, side: int, image_format: Image.Format) -> RefCounted:
	var chain: RefCounted = new()
	chain.size = side
	chain.format = image_format
	chain._file = FileAccess.open(path, FileAccess.READ)
	return chain


static func level_start(side: int, level: int) -> int:
	var offset := 0
	for finer in level:
		var blocks := maxi(1, (side >> finer) / 4)
		offset += blocks * blocks * BLOCK_BYTES
	return offset


func blocks_per_side(level: int) -> int:
	return maxi(1, (size >> level) / 4)


## One row of blocks; the row wraps around, so borders repeat the opposite side of the texture.
func block_row(level: int, row: int) -> PackedByteArray:
	var side := blocks_per_side(level)
	var pitch := side * BLOCK_BYTES
	var offset := level_start(size, level) + posmod(row, side) * pitch
	if _file == null:
		return _bytes.slice(offset, offset + pitch)
	_file.seek(offset)
	return _file.get_buffer(pitch)
