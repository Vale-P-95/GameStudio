# PROTOTYPE - NOT FOR PRODUCTION
## Seeds read from a .celle file (see semina/): each element has the outline of a cell painted in the
## texture of the host, and the height of the skin under its rim. Same fields as AnchorSeeder.
class_name CellSeeds
extends AnchorSeeder

const COLUMNS := 256
const STILL_TEXELS := 4
const OUTLINE_TEXELS := 8

## Per element: uv of the middle, uv across and along (half sizes), height of the middle, 2 = its uv
## is on the sheet of patches (else the grey tint of the host there); then the quadric of the skin under it. Four RGBAF texels.
var still: ImageTexture
## 16 radii (0..2 half sizes) and 16 heights of the skin under them (-1..1 sizes). Eight RGBA8 texels.
var outline: ImageTexture
## Farthest point of an outline from its middle, over the length of the element.
var reach := 1.4
## Bytes of the two textures.
var texture_bytes := 0


## Reads `path`; null when it is missing or broken.
static func read(path: String) -> CellSeeds:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		push_error("Cells not found: %s" % path)
		return null
	var head: Variant = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	if not head is Dictionary or (head.get("blobs", []) as Array).size() != 5:
		push_error("Not a file of cells: %s" % path)
		return null
	var one := CellSeeds.new()
	one.count = int(head.count)
	one.vertex_count = int(head.vertices)
	one.triangle_count = one.count
	one.longest = head.longest
	one.reach = head.get("reach", one.reach)
	one.vertices = file.get_buffer(int(head.blobs[0]))
	one.indices = file.get_buffer(int(head.blobs[1]))
	one.anchors = file.get_buffer(int(head.blobs[2]))
	one.still = _table(file.get_buffer(int(head.blobs[3])), one.count, STILL_TEXELS, Image.FORMAT_RGBAF)
	one.outline = _table(
		file.get_buffer(int(head.blobs[4])), one.count, OUTLINE_TEXELS, Image.FORMAT_RGBA8
	)
	one.texture_bytes = int(head.blobs[3]) + int(head.blobs[4])
	return one


static func _table(data: PackedByteArray, many: int, texels: int, format: Image.Format) -> ImageTexture:
	var rows := ceili(float(many) / COLUMNS)
	data.resize(rows * COLUMNS * data.size() / many)
	return ImageTexture.create_from_image(
		Image.create_from_data(COLUMNS * texels, rows, false, format, data)
	)
