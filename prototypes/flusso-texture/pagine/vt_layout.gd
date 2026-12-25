# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Page geometry shared by the cutter, the cache, the analysis and the shader. Pure maths, no GPU.
## Example: `var layout := VtLayout.new(128, 8, 2); layout.tile_side(0)  # 144`

const BLOCK := 4
const BLOCK_BYTES := 16  # BC7 and BC5

var payload: int  ## Texels of the virtual texture covered by one page side.
var border: int  ## Extra texels on each side at mip 0 of the tile.
var mips: int  ## 1 = plain tile, 2 = the tile also holds its own half-size mip.


func _init(payload_ := 128, border_ := 8, mips_ := 2) -> void:
	payload = payload_
	border = border_
	mips = mips_


func tile_side(mip := 0) -> int:
	return (payload + 2 * border) >> mip


## Bytes of one map of one page, all tile mips.
func tile_bytes() -> int:
	var total := 0
	for mip in mips:
		var blocks := tile_side(mip) / BLOCK
		total += blocks * blocks * BLOCK_BYTES
	return total


## True when tiles start and end on compressed blocks, so blocks are copied and never encoded again.
func is_block_aligned() -> bool:
	for mip in mips:
		if (border >> mip) % BLOCK != 0 or (payload >> mip) % BLOCK != 0:
			return false
	return true


## Highest anisotropy whose footprint stays inside the border (derivation in README.md).
## The read level L is floor(lod), so a footprint is at most 2 * N texels long at tile mip 0: N on each
## side of the pixel, plus one texel of the coarsest tile mip for the bilinear filter.
func max_anisotropy() -> int:
	return border - (1 << (mips - 1))


## Page levels of a square virtual texture: the last level is one single page.
func level_count(size: int) -> int:
	var count := 1
	while (payload << (count - 1)) < size:
		count += 1
	return count


static func pages_per_side(levels: int, level: int) -> int:
	return 1 << (levels - 1 - level)


## Position of a level in a list that starts with level 0 and goes row by row.
static func level_offset(levels: int, level: int) -> int:
	var offset := 0
	for finer in level:
		var side := pages_per_side(levels, finer)
		offset += side * side
	return offset


static func page_index(levels: int, level: int, x: int, y: int) -> int:
	return level_offset(levels, level) + y * pages_per_side(levels, level) + x


## One integer for a page of any virtual texture. Sorting keys puts finer levels first.
static func key(vt: int, level: int, x: int, y: int) -> int:
	return (level << 40) | (vt << 32) | (y << 16) | x


static func key_vt(k: int) -> int:
	return (k >> 32) & 0xFF


static func key_level(k: int) -> int:
	return k >> 40


static func key_page(k: int) -> Vector2i:
	return Vector2i(k & 0xFFFF, (k >> 16) & 0xFFFF)
