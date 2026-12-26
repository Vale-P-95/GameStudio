class_name TextureLevels
extends RefCounted
## The chain of smaller and smaller copies (mip levels) inside an imported texture file, and which
## of them a surface needs from a distance. It reads any level with one seek, so a texture can be
## brought back to the card at half or a quarter of its side without touching the rest of the file.
##
## The reader never changes after `open`, so any thread can use it.
## Example:
##     var levels := TextureLevels.open(texture.load_path)
##     if levels != null:
##         var quarter := levels.read(2)

const HEADER_BYTES := 52
const DATA_FORMAT_IMAGE := 0
## Bytes of a block of 4x4 texels. A format that is not here is left as it is.
const BLOCK_BYTES: Dictionary[int, int] = {
	Image.FORMAT_DXT1: 8,
	Image.FORMAT_DXT5: 16,
	Image.FORMAT_RGTC_R: 8,
	Image.FORMAT_RGTC_RG: 16,
	Image.FORMAT_BPTC_RGBA: 16,
}
## Triangles of a surface looked at to know how dense its UVs are.
const TRIANGLE_SAMPLES := 1500
## Share of the area, the one with the sparsest UVs, that is not counted: seams and slivers.
const SPARSE_SHARE := 0.02

var path: String
var width: int
var height: int
var format: Image.Format
var count: int
## Where each level starts inside the chain; the last element is the length of all.
var offsets: PackedInt64Array


## Returns null when the file is not a chain of block compressed levels.
static func open(file_path: String) -> TextureLevels:
	var file := FileAccess.open(file_path, FileAccess.READ)
	if file == null or file.get_length() < HEADER_BYTES:
		return null
	if file.get_buffer(4).get_string_from_ascii() != "GST2" or file.get_32() != 1:
		return null
	var levels := TextureLevels.new()
	levels.path = file_path
	levels.width = file.get_32()
	levels.height = file.get_32()
	file.seek(36)
	if file.get_32() != DATA_FORMAT_IMAGE:
		return null
	# A size limit in the import settings stores a picture smaller than the declared one.
	var whole := file.get_16() == levels.width and file.get_16() == levels.height
	levels.count = file.get_32() + 1
	levels.format = file.get_32() as Image.Format
	if not whole or levels.count < 2 or not BLOCK_BYTES.has(levels.format):
		return null
	levels.offsets = offsets_of(
		levels.width, levels.height, BLOCK_BYTES[levels.format], levels.count
	)
	if file.get_length() < HEADER_BYTES + levels.offsets[levels.count]:
		return null
	return levels


## Where each level of a picture starts, in bytes; one more element holds the total.
static func offsets_of(
	wide: int, tall: int, block_bytes: int, level_count: int
) -> PackedInt64Array:
	var result := PackedInt64Array([0])
	for level in level_count:
		var across := (maxi(wide >> level, 1) + 3) >> 2
		var down := (maxi(tall >> level, 1) + 3) >> 2
		result.append(result[level] + across * down * block_bytes)
	return result


## Bytes that the texture takes with `level` as its largest picture.
func bytes_from(level: int) -> int:
	return offsets[count] - offsets[level]


## First level whose longest side is not above `side` texels.
func level_for_side(side: int) -> int:
	var level := 0
	while level < count - 1 and maxi(width, height) >> level > side:
		level += 1
	return level


## The picture that starts at `level`, with everything coarser. Null when the file cannot be read.
func read(level: int) -> Image:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	file.seek(HEADER_BYTES + offsets[level])
	var bytes := file.get_buffer(bytes_from(level))
	if bytes.size() != bytes_from(level):
		return null
	var wide := maxi(width >> level, 1)
	var tall := maxi(height >> level, 1)
	return Image.create_from_data(wide, tall, level < count - 1, format, bytes)


# --- How much of it a surface shows -----------------------------------------------------------


## Pixels that one metre covers at one metre from the camera, where the screen is densest: in its
## corners a pixel sees a smaller piece of a surface than in the middle.
static func pixels_per_metre(screen_height: float, fov_y: float, aspect: float) -> float:
	var up := tan(fov_y * 0.5)
	return screen_height / (2.0 * up) * (1.0 + up * up * (1.0 + aspect * aspect))


## The level a surface reads from `distance` metres, as a fraction: 0 is the full picture, one more
## is half of its side. `texels` are the texels on one metre where they are sparsest.
static func level_at(texels: float, distance: float, pixels: float) -> float:
	return maxf(0.0, log(maxf(texels * distance / pixels, 1.0)) / log(2.0))


## UV units on one metre of a surface along the direction where they are fewest, but for the
## SPARSE_SHARE of its area. 0 when it cannot be told: the texture is then always needed whole.
static func sparsest_uv(mesh: Mesh, surface: int) -> float:
	if mesh is ArrayMesh:
		if (mesh as ArrayMesh).surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			return 0.0
	var arrays := mesh.surface_get_arrays(surface)
	if arrays.is_empty() or arrays[Mesh.ARRAY_TEX_UV] == null:
		return 0.0
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order := PackedInt32Array()
	if arrays[Mesh.ARRAY_INDEX] != null:
		order = arrays[Mesh.ARRAY_INDEX]
	var corners := order.size() if not order.is_empty() else points.size()
	@warning_ignore("integer_division")
	var triangles := corners / 3
	var found := PackedVector2Array()
	var whole := 0.0
	@warning_ignore("integer_division")
	for i in range(0, triangles, maxi(1, triangles / TRIANGLE_SAMPLES)):
		var a := i * 3
		var b := a + 1
		var c := a + 2
		if not order.is_empty():
			a = order[a]
			b = order[b]
			c = order[c]
		var side := points[b] - points[a]
		var other := points[c] - points[a]
		var area := side.cross(other).length()
		if area <= 1e-12:
			continue
		found.append(Vector2(sparse_side(side, other, uvs[b] - uvs[a], uvs[c] - uvs[a]), area))
		whole += area
	found.sort()
	var passed := 0.0
	for pair in found:
		passed += pair.y
		if passed > whole * SPARSE_SHARE:
			return pair.x
	return 0.0


## UV units per metre of one triangle along the direction where they change least, from two of its
## sides in space and in the UV plane.
static func sparse_side(
	side: Vector3, other: Vector3, uv_side: Vector2, uv_other: Vector2
) -> float:
	# The sides in a flat frame of the triangle: `side` lies on the first axis.
	var along := side.length()
	var first := other.dot(side) / along
	var second := side.cross(other).length() / along
	var by_x := uv_side / along
	var by_y := (uv_other - by_x * first) / second
	# The smaller singular value of the matrix with these two columns.
	var sum := by_x.length_squared() + by_y.length_squared()
	var turned := by_x.cross(by_y)
	var gap := sqrt(maxf(0.0, sum * sum - 4.0 * turned * turned))
	return sqrt(maxf(0.0, (sum - gap) * 0.5))
