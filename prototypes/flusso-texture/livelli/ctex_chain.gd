# PROTOTYPE - NOT FOR PRODUCTION
class_name CtexChain
extends RefCounted
## Index of the mip chain stored in a `.ctex` file: reads any tail of it with one seek.
##
## Immutable after `open`, so it can be used from any thread.
## Usage:
##     var chain := CtexChain.open("res://.godot/imported/rock.png-ab12.s3tc.ctex")
##     if chain != null:
##         var small: Image = chain.read_tail(chain.level_for_side(256))

const HEADER_BYTES := 52
const DATA_FORMAT_IMAGE := 0
## Bytes of a 4x4 block. A format that is not here is not streamed.
const BLOCK_BYTES := {
	Image.FORMAT_DXT1: 8, Image.FORMAT_DXT3: 16, Image.FORMAT_DXT5: 16,
	Image.FORMAT_RGTC_R: 8, Image.FORMAT_RGTC_RG: 16, Image.FORMAT_BPTC_RGBA: 16,
	Image.FORMAT_BPTC_RGBF: 16, Image.FORMAT_BPTC_RGBFU: 16, Image.FORMAT_DXT5_RA_AS_RG: 16,
}

var path: String
## First 36 bytes, copied as they are into a reduced file: declared size and import flags.
var header: PackedByteArray
var width: int
var height: int
var format: Image.Format
var level_count: int
## Byte offset of every level inside the chain; one more element holds the total.
var offsets: PackedInt64Array


## Returns null when the file is not a block compressed chain with mipmaps.
static func open(file_path: String) -> CtexChain:
	var file := FileAccess.open(file_path, FileAccess.READ)
	if file == null or file.get_length() < HEADER_BYTES:
		return null
	if file.get_buffer(4).get_string_from_ascii() != "GST2" or file.get_32() != 1:
		return null
	var chain := CtexChain.new()
	chain.path = file_path
	file.seek(0)
	chain.header = file.get_buffer(36)
	file.seek(8)
	chain.width = file.get_32()
	chain.height = file.get_32()
	file.seek(36)
	if file.get_32() != DATA_FORMAT_IMAGE:
		return null
	# An import size limit makes the stored image smaller than the declared size.
	if file.get_16() != chain.width or file.get_16() != chain.height:
		return null
	chain.level_count = file.get_32() + 1
	chain.format = file.get_32() as Image.Format
	if chain.level_count < 2 or not BLOCK_BYTES.has(chain.format):
		return null
	chain.offsets = chain_offsets(chain.width, chain.height, BLOCK_BYTES[chain.format], chain.level_count)
	if file.get_length() < HEADER_BYTES + chain.offsets[chain.level_count]:
		return null
	return chain


static func chain_offsets(w: int, h: int, block_bytes: int, levels: int) -> PackedInt64Array:
	var result := PackedInt64Array([0])
	for level: int in levels:
		var blocks := ((maxi(w >> level, 1) + 3) >> 2) * ((maxi(h >> level, 1) + 3) >> 2)
		result.append(result[level] + blocks * block_bytes)
	return result


## Finest level whose longest side is not above `side` pixels.
func level_for_side(side: int) -> int:
	var level := 0
	while level < level_count - 1 and maxi(width, height) >> level > side:
		level += 1
	return level


## Bytes from `level` to the end of the chain: what the texture costs with that level on top.
func bytes_from(level: int) -> int:
	return offsets[level_count] - offsets[level]


## Reads `level` and everything coarser. The finer levels are never touched.
func read_tail(level: int) -> Image:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	file.seek(HEADER_BYTES + offsets[level])
	var bytes := file.get_buffer(bytes_from(level))
	if bytes.size() != bytes_from(level):
		return null
	return Image.create_from_data(
		maxi(width >> level, 1), maxi(height >> level, 1), level < level_count - 1, format, bytes
	)


## Writes a chain in the layout of the engine importer.
static func write(file_path: String, w: int, h: int, fmt: Image.Format, levels: int, data: PackedByteArray) -> bool:
	var head := StreamPeerBuffer.new()
	head.put_data("GST2".to_ascii_buffer())
	for value: int in [1, w, h, (1 << 22) | (1 << 23), 0, 0, 0, 0]:
		head.put_u32(value)
	return _store(file_path, _file(head.data_array, w, h, fmt, levels, data))


## The whole reduced file: starts at `level` but still declares the full size.
func tail_file(level: int, data: PackedByteArray) -> PackedByteArray:
	return _file(header, maxi(width >> level, 1), maxi(height >> level, 1), format, level_count - level, data)


func write_tail(file_path: String, level: int, data: PackedByteArray) -> bool:
	return _store(file_path, tail_file(level, data))


static func _file(head: PackedByteArray, w: int, h: int, fmt: Image.Format, levels: int, data: PackedByteArray) -> PackedByteArray:
	var bytes := head.duplicate()
	bytes.resize(HEADER_BYTES)
	bytes.encode_u32(36, DATA_FORMAT_IMAGE)
	bytes.encode_u16(40, w)
	bytes.encode_u16(42, h)
	bytes.encode_u32(44, levels - 1)
	bytes.encode_u32(48, fmt)
	bytes.append_array(data)
	return bytes


static func _store(file_path: String, bytes: PackedByteArray) -> bool:
	var file := FileAccess.open(file_path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_buffer(bytes)
	return file.get_error() == OK
