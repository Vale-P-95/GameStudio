## The sea of the new harbour and the bed under it. Both come from data/porto_mare.bin, written by
## tools/blender/narrows_porto/mare.py: how the swell travels round the rocks and up to the beach,
## and how deep the bed lies. It keeps the water clock (`water_time`) that all the waters read.
class_name HarbourSea
extends Node3D

const SEA := preload("res://assets/art/shaders/harbour_sea.gdshader")
## Cells on a side of the map, one metre each, and its first corner (x, z).
const SIDE := 256
const CORNER := Vector2(-150.0, -150.0)
## Channel of the map that holds the height of the bed.
const BED := 3

@export_file("*.bin") var map_path := "res://src/levels/narrows_porto/data/porto_mare.bin"
## Height of the still sea (m).
@export var level := -0.3
## Half the height of the swell out at sea (m): 0.22 on a fair day.
@export var swell := 0.22
## Half side of the sheet of water that follows the camera (m), and its cells on a side.
@export var half_size := 900.0
@export var cells := 224
## Part of the bed that is already there, as sand of the harbour (x, z, width, depth).
@export var dry_sand := Rect2(-2.0, 0.0, 62.0, 40.0)

var time := 0.0
var map: Image
var chart: ImageTexture
var water: MeshInstance3D


func _process(delta: float) -> void:
	time += delta
	RenderingServer.global_shader_parameter_set(&"water_time", time)
	var camera := get_viewport().get_camera_3d()
	if water == null or camera == null:
		return
	# By whole steps, or the corners of the sheet would slide along the waves.
	var step := half_size / cells * 2.0
	water.position.x = snappedf(camera.global_position.x, step)
	water.position.z = snappedf(camera.global_position.z, step)


## Lays the bed, painted with `sand`, and the water over it.
func build(sand: ShaderMaterial, layer: int) -> void:
	map = read_map(map_path)
	chart = ImageTexture.create_from_image(map)
	_lay_bed(sand, layer)
	water = MeshInstance3D.new()
	water.name = "Water"
	water.mesh = WaterMotion.graded_grid(half_size, cells)
	water.custom_aabb = AABB(
		Vector3(-half_size, -3.0, -half_size), Vector3(half_size * 2.0, 6.0, half_size * 2.0)
	)
	water.position.y = level
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := ShaderMaterial.new()
	paint.shader = SEA
	paint.set_shader_parameter(
		&"ripples_a", StorybookAtmosphere.noise_texture(512, 7.0, 4, 21, true)
	)
	paint.set_shader_parameter(
		&"ripples_b", StorybookAtmosphere.noise_texture(512, 11.0, 3, 37, true)
	)
	paint.set_shader_parameter(&"lace", lace_texture(512))
	tell(paint)
	water.material_override = paint
	add_child(water)


## Gives a material that includes harbour_waves.gdshaderinc what it has to know of this sea.
func tell(paint: ShaderMaterial) -> void:
	paint.set_shader_parameter(&"sea_map", chart)
	paint.set_shader_parameter(&"map_corner", CORNER)
	paint.set_shader_parameter(&"map_side", float(SIDE))
	paint.set_shader_parameter(&"sea_level", level)
	paint.set_shader_parameter(&"swell", swell)


## Height of the bed at a point (m): the nearest cell of the map.
func bed_at(at: Vector2) -> float:
	var cell := Vector2i((at - CORNER).floor()).clamp(Vector2i.ZERO, Vector2i.ONE * (SIDE - 1))
	return map.get_pixelv(cell)[BED]


## The map as a picture of half floats, or null when the file is not the one expected.
static func read_map(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.size() != SIDE * SIDE * 8:
		push_error("Sea map of the wrong size: %s" % path)
		return null
	return Image.create_from_data(SIDE, SIDE, false, Image.FORMAT_RGBAH, bytes)


## Cells with bright walls, seamless: the lace of the foam and the light on the bed.
static func lace_texture(side: int) -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_DIV
	noise.seed = 5
	noise.frequency = 9.0 / side
	noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	noise.domain_warp_enabled = true
	noise.domain_warp_amplitude = 22.0
	noise.domain_warp_frequency = 6.0 / side
	var image := noise.get_seamless_image(side, side, false, false, 0.25, true)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


func _lay_bed(sand: ShaderMaterial, layer: int) -> void:
	var heights := PackedFloat32Array()
	var points := PackedVector3Array()
	for j in SIDE:
		for i in SIDE:
			var high: float = map.get_pixel(i, j)[BED]
			heights.append(high)
			points.append(Vector3(CORNER.x + i + 0.5, high, CORNER.y + j + 0.5))
	var corners := PackedInt32Array()
	var inside := dry_sand.grow(-1.0)
	for j in SIDE - 1:
		for i in SIDE - 1:
			var a := j * SIDE + i
			if inside.has_point(Vector2(points[a].x, points[a].z)):
				continue
			corners.append_array([a, a + 1, a + SIDE, a + 1, a + SIDE + 1, a + SIDE])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = corners
	var tool := SurfaceTool.new()
	tool.create_from_arrays(arrays)
	tool.generate_normals()
	var bed := MeshInstance3D.new()
	bed.name = "Bed"
	bed.mesh = tool.commit()
	bed.material_override = sand
	# The very same height as the sand of the harbour where the two meet.
	bed.position.y = -0.004
	add_child(bed)
	var shape := HeightMapShape3D.new()
	shape.map_width = SIDE
	shape.map_depth = SIDE
	shape.map_data = heights
	var body := StaticBody3D.new()
	body.name = "BedBody"
	body.collision_layer = layer
	body.collision_mask = 0
	var hold := CollisionShape3D.new()
	hold.shape = shape
	hold.position = Vector3(CORNER.x + SIDE * 0.5, -0.004, CORNER.y + SIDE * 0.5)
	body.add_child(hold)
	add_child(body)
