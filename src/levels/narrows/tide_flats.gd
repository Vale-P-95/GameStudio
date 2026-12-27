## The flats the ebb leaves bare: a skin laid on the low ground of both shores that darkens the
## wet sand and draws the tide pools, their foam rims and the rivulets running back to the sea.
## Here and there the waves have scoured the sand off the bedrock: dark wet shelves with barnacles,
## only under the line of high water. Pools that dry out high on the shore leave a rim of salt.
## The outlines come from noise in the shader, so they stay smooth on the 1 m terrain grid.
## A second sheet follows the water line, over sea and ground alike: the wash that runs up the
## sand, its thread of foam and the dark band it leaves hide where the flat sea cuts the grid.
class_name NarrowsTideFlats
extends Node3D

const SHADER := preload("res://assets/art/shaders/tide_flats.gdshader")
## Ground between these heights over the sea takes the skin (m).
const LOW := -0.12
const HIGH := 1.15
## Lift over the terrain, against z-fighting (m).
const LIFT := 0.03
## Steeper squares are rock or a scarp the water never rests on (m of rise in a square).
const STEEPEST := 2.0
const LINE_SHADER := preload("res://assets/art/shaders/tide_line.gdshader")
## Lift of the wash over sea and ground, just over the skin (m).
const LINE_LIFT := 0.045
## The wash is searched from this far out at sea to this far up the shore (m), along the slope.
const LINE_FROM := -4.8
const LINE_TO := 3.4
## Heights over the sea out of which there is no wash, however gentle the slope (m).
const LINE_LOW := -1.4
const LINE_HIGH := 0.8
## The gentlest slope the wash is measured on: flatter ground counts as this.
const LINE_SLOPE := 0.07
const SAND := "silt"
## Side of a square of the skin that is culled on its own (m).
const CHUNK := 96
## The painted rock of the shelves the ebb uncovers (tools/art/ground_plates/narrows.json).
const PLATE := "narrows"
const SHELF := "wet_rock"
## Side of the noises in texels, before they are halved.
const NOISE_SIZE := 512
## Ground read around the area, for the slope and the softened heights (m).
const MARGIN := 3
## The skin thins out over this much ground before paving and dry flats (m).
const EDGE := 3.5

var _corner := Vector2i.ZERO
var _wide := 0
## Heights over the sea on the metre grid, and the same softened over the neighbours.
var _heights := PackedFloat32Array()
var _soft := PackedFloat32Array()


## Lays the skin inside `area` (x, z in metres), leaving out the paved rectangles
## [x0, z0, x1, z1], with no straight cut along them. `height_at` takes x and z and returns the
## ground height.
func build(area: Rect2i, height_at: Callable, sea: float, paved: Array) -> void:
	_read_ground(area, height_at, sea)
	var noise := _noise()
	var skin := _material(sea, noise)
	var line := _line_material(noise)
	for cx in range(area.position.x, area.end.x, CHUNK):
		for cz in range(area.position.y, area.end.y, CHUNK):
			var here := Rect2(cx, cz, CHUNK, CHUNK).grow(EDGE)
			var near := paved.filter(
				func(r: Array) -> bool:
					return here.intersects(Rect2(r[0], r[1], r[2] - r[0], r[3] - r[1]))
			)
			_add_sheet(_chunk(Vector2i(cx, cz), sea, near), skin)
			_add_sheet(_line_chunk(Vector2i(cx, cz), sea, near), line)
	_heights.clear()
	_soft.clear()


func _add_sheet(mesh: ArrayMesh, material: ShaderMaterial) -> void:
	if mesh == null:
		return
	var sheet := MeshInstance3D.new()
	sheet.mesh = mesh
	sheet.material_override = material
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.visibility_range_end = 260.0  # the shader has faded it out well before
	add_child(sheet)


func _read_ground(area: Rect2i, height_at: Callable, sea: float) -> void:
	_corner = area.position - Vector2i.ONE * MARGIN
	_wide = area.size.x + MARGIN * 2 + 1
	var deep := area.size.y + MARGIN * 2 + 1
	_heights.resize(_wide * deep)
	for z in deep:
		for x in _wide:
			var h: float = height_at.call(float(_corner.x + x), float(_corner.y + z))
			_heights[z * _wide + x] = h - sea
	_soft = _heights.duplicate()
	for z in range(1, deep - 1):
		for x in range(1, _wide - 1):
			var sum := 0.0
			for dz in range(-1, 2):
				for dx in range(-1, 2):
					var weight := float((2 - absi(dx)) * (2 - absi(dz)))
					sum += _heights[(z + dz) * _wide + x + dx] * weight
			_soft[z * _wide + x] = sum / 16.0


func _cell(x: int, z: int) -> int:
	return (z - _corner.y) * _wide + x - _corner.x


## Rise of the softened ground at a corner of the grid, along x and z.
func _rise(cell: int) -> Vector2:
	return Vector2(
		(_soft[cell + 1] - _soft[cell - 1]) * 0.5, (_soft[cell + _wide] - _soft[cell - _wide]) * 0.5
	)


## The corners of a square of the grid, as two triangles folded along the higher diagonal: the
## ground is never above them, whichever way it folds its own.
func _fold(cells: Array[int]) -> Array[int]:
	var one := _heights[cells[0]] + _heights[cells[2]]
	var other := _heights[cells[1]] + _heights[cells[3]]
	return [0, 1, 2, 0, 2, 3] if one >= other else [0, 1, 3, 1, 2, 3]


func _square(x: int, z: int) -> Array[int]:
	return [_cell(x, z), _cell(x + 1, z), _cell(x + 1, z + 1), _cell(x, z + 1)]


func _chunk(corner: Vector2i, sea: float, paved: Array) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 0
	for x in range(corner.x, corner.x + CHUNK):
		for z in range(corner.y, corner.y + CHUNK):
			if _is_paved(x, z, paved):
				continue
			var cells := _square(x, z)
			var lowest := INF
			var highest := -INF
			for cell in cells:
				lowest = minf(lowest, _heights[cell])
				highest = maxf(highest, _heights[cell])
			if highest < LOW or lowest > HIGH or highest - lowest > STEEPEST:
				continue
			for i in _fold(cells):
				var rise := _rise(cells[i])
				surface.set_normal(Vector3(-rise.x, 1.0, -rise.y).normalized())
				surface.set_uv(Vector2(_off_paving(cells[i], paved), 0.0))
				surface.add_vertex(_at(cells[i], sea + _heights[cells[i]] + LIFT))
			count += 1
	if count == 0:
		return null
	surface.index()
	return surface.commit()


func _at(cell: int, y: float) -> Vector3:
	return Vector3(_corner.x + cell % _wide, y, _corner.y + floori(float(cell) / _wide))


## The sheet of the wash. UV: height over the sea, as it is and softened; UV2.x: the slope.
func _line_chunk(corner: Vector2i, sea: float, paved: Array) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 0
	for x in range(corner.x, corner.x + CHUNK):
		for z in range(corner.y, corner.y + CHUNK):
			var cells := _square(x, z)
			var lowest := INF
			var highest := -INF
			var nearest := INF
			var farthest := -INF
			for cell in cells:
				lowest = minf(lowest, _heights[cell])
				highest = maxf(highest, _heights[cell])
				var away := _soft[cell] / maxf(_rise(cell).length(), LINE_SLOPE)
				nearest = minf(nearest, away)
				farthest = maxf(farthest, away)
			if highest < LINE_LOW or lowest > LINE_HIGH:
				continue
			if farthest < LINE_FROM or nearest > LINE_TO or _is_paved(x, z, paved):
				continue
			for i in _fold(cells):
				var up := _heights[cells[i]]
				surface.set_normal(Vector3.UP)
				surface.set_uv(Vector2(up, _soft[cells[i]]))
				surface.set_uv2(Vector2(_rise(cells[i]).length(), 0.0))
				surface.add_vertex(_at(cells[i], sea + maxf(up, 0.0) + LINE_LIFT))
			count += 1
	if count == 0:
		return null
	surface.index()
	return surface.commit()


## 0 at the rim of the nearest paved or dry rectangle, 1 from EDGE metres away on.
func _off_paving(cell: int, paved: Array) -> float:
	var at := Vector2(_corner.x + cell % _wide, _corner.y + floori(float(cell) / _wide))
	var nearest := EDGE
	for rect: Array in paved:
		var away := Vector2(
			maxf(maxf(rect[0] - at.x, at.x - rect[2]), 0.0),
			maxf(maxf(rect[1] - at.y, at.y - rect[3]), 0.0)
		)
		nearest = minf(nearest, away.length())
	return nearest / EDGE


func _is_paved(x: int, z: int, paved: Array) -> bool:
	for rect: Array in paved:
		if x + 1 > rect[0] and x < rect[2] and z + 1 > rect[1] and z < rect[3]:
			return true
	return false


func _material(sea: float, noise: Texture2D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("noise", noise)
	material.set_shader_parameter("sea", sea)
	material.set_shader_parameter("shelf", load(GroundPlates.path(PLATE, SHELF, "albedo")))
	material.set_shader_parameter("shelf_bump", load(GroundPlates.path(PLATE, SHELF, "normal")))
	material.set_shader_parameter("shelf_metres", GroundPlates.metres(PLATE)[SHELF])
	material.render_priority = -1  # under the sheet of the sea
	return material


func _line_material(noise: Texture2D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = LINE_SHADER
	material.set_shader_parameter("noise", noise)
	material.set_shader_parameter("sand", load(GroundPlates.path(PLATE, SAND, "albedo")))
	material.set_shader_parameter("sand_metres", GroundPlates.metres(PLATE)[SAND])
	material.render_priority = 1  # over the sheet of the sea
	return material


## Four seamless noises packed in the channels of one texture, so the shader fetches less. Each
## texel is the mean of four, in half floats: the steps of 8 bits drew a hatching on thin lines.
func _noise() -> ImageTexture:
	var side := floori(NOISE_SIZE / 2.0)
	var data := PackedFloat32Array()
	data.resize(side * side * 4)
	for i in 4:
		var noise := FastNoiseLite.new()
		noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		noise.seed = 909 + i * 17
		noise.frequency = 0.02
		noise.fractal_octaves = 3
		var layer := noise.get_seamless_image(NOISE_SIZE, NOISE_SIZE)
		layer.convert(Image.FORMAT_L8)
		var texels := layer.get_data()
		for y in side:
			for x in side:
				var from := (y * NOISE_SIZE + x) * 2
				var sum := texels[from] + texels[from + 1]
				sum += texels[from + NOISE_SIZE] + texels[from + NOISE_SIZE + 1]
				data[(y * side + x) * 4 + i] = sum / 1020.0
	var bytes := data.to_byte_array()
	var image := Image.create_from_data(side, side, false, Image.FORMAT_RGBAF, bytes)
	image.convert(Image.FORMAT_RGBAH)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
