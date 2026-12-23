## The flats the ebb leaves bare: a skin laid on the low ground of both shores that darkens the
## wet sand and draws the tide pools, their foam rims and the rivulets running back to the sea.
## The outlines come from noise in the shader, so they stay smooth on the 1 m terrain grid.
class_name NarrowsTideFlats
extends Node3D

const SHADER := preload("res://assets/art/shaders/tide_flats.gdshader")
## Ground between these heights over the sea takes the skin (m).
const LOW := -0.12
const HIGH := 1.15
## Lift over the terrain, against z-fighting (m).
const LIFT := 0.03
## Side of a square of the skin that is culled on its own (m).
const CHUNK := 96
## Side of the noise texture in texels.
const NOISE_SIZE := 512


## Lays the skin inside `area` (x, z in metres), leaving out the paved rectangles
## [x0, z0, x1, z1]. `height_at` takes x and z and returns the ground height.
func build(area: Rect2i, height_at: Callable, sea: float, paved: Array) -> void:
	var material := _material(sea)
	for cx in range(area.position.x, area.end.x, CHUNK):
		for cz in range(area.position.y, area.end.y, CHUNK):
			var mesh := _chunk(Vector2i(cx, cz), height_at, sea, paved)
			if mesh == null:
				continue
			var skin := MeshInstance3D.new()
			skin.mesh = mesh
			skin.material_override = material
			skin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			skin.visibility_range_end = 260.0  # the shader has faded it out well before
			add_child(skin)


func _chunk(corner: Vector2i, height_at: Callable, sea: float, paved: Array) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 0
	for x in range(corner.x, corner.x + CHUNK):
		for z in range(corner.y, corner.y + CHUNK):
			if _is_paved(x, z, paved):
				continue
			var spots: Array[Vector3] = []
			var lowest := INF
			var highest := -INF
			for step: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var h: float = height_at.call(float(x + step.x), float(z + step.y))
				lowest = minf(lowest, h)
				highest = maxf(highest, h)
				spots.append(Vector3(x + step.x, h + LIFT, z + step.y))
			if highest < sea + LOW or lowest > sea + HIGH or highest - lowest > 0.7:
				continue
			for i: int in [0, 1, 2, 0, 2, 3]:
				surface.set_normal(Vector3.UP)
				surface.add_vertex(spots[i])
			count += 1
	if count == 0:
		return null
	surface.index()
	surface.generate_normals()
	return surface.commit()


func _is_paved(x: int, z: int, paved: Array) -> bool:
	for rect: Array in paved:
		if x + 1 > rect[0] and x < rect[2] and z + 1 > rect[1] and z < rect[3]:
			return true
	return false


func _material(sea: float) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("noise", _noise())
	material.set_shader_parameter("sea", sea)
	material.render_priority = -1  # under the sheet of the sea
	return material


## Four seamless noises packed in the channels of one texture, so the shader fetches less.
func _noise() -> ImageTexture:
	var channels: Array[PackedByteArray] = []
	for i in 4:
		var noise := FastNoiseLite.new()
		noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		noise.seed = 909 + i * 17
		noise.frequency = 0.02
		noise.fractal_octaves = 3
		var layer := noise.get_seamless_image(NOISE_SIZE, NOISE_SIZE)
		layer.convert(Image.FORMAT_L8)
		channels.append(layer.get_data())
	var data := PackedByteArray()
	data.resize(NOISE_SIZE * NOISE_SIZE * 4)
	for pixel in NOISE_SIZE * NOISE_SIZE:
		for i in 4:
			data[pixel * 4 + i] = channels[i][pixel]
	var image := Image.create_from_data(NOISE_SIZE, NOISE_SIZE, false, Image.FORMAT_RGBA8, data)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
