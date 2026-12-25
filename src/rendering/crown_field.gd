## How much crown the light crosses to reach a leaf of a tree, for every direction: a small volume
## baked by tools/art/crown_light/bake_crowns.py, read by crown_leaves.gdshader while
## LightInMatter is on. One volume serves every level of detail of the model.
class_name CrownField
extends Resource

const DIR := "res://assets/art/3d/environments/trees/light/"
const LEAVES := preload("res://assets/art/shaders/crown_leaves.gdshader")
## Bytes per cell: three of direction, one of core (crown_unpack).
const CELL_BYTES := 4
## Optical depth stored as a full byte: CROWN_RANGE of crown_light.gdshaderinc.
const RANGE := 8.0

## Cells along x, y, z; lowest corner and side of a cell in metres, in the space of the mesh.
@export var cells := Vector3i.ONE
@export var low := Vector3.ZERO
@export var cell := 1.0
## Brings the mean sky of the leaves in sight back to 1, and the openness (AO) of today there.
@export var sky_gain := 1.0
@export var openness := 1.0
## By atlas the model wears: mean linear colour of its painted leaves, and light that crosses one
## of them over the light it gives back.
@export var paints: Dictionary = {}
@export var passing: Dictionary = {}
@export var data := PackedByteArray()

var _volume: ImageTexture3D


## The field of a model ("tree_oak_a"), or null: such a tree keeps the look it has.
static func of(model: String) -> CrownField:
	var path := "%s%s.tres" % [DIR, model]
	if not ResourceLoader.exists(path):
		return null
	var field := load(path) as CrownField
	return field if field != null and field.is_whole() else null


func is_whole() -> bool:
	return cells.x * cells.y * cells.z * CELL_BYTES == data.size() and not data.is_empty()


## Turns a material of storybook_leaves into one of crown_leaves, its look kept.
func dress(paint: ShaderMaterial, atlas: String) -> void:
	paint.shader = LEAVES
	paint.set_shader_parameter("field_tex", volume())
	paint.set_shader_parameter("field_low", low)
	paint.set_shader_parameter("field_size", Vector3(cells) * cell)
	paint.set_shader_parameter("sky_gain", sky_gain)
	paint.set_shader_parameter("openness", openness)
	paint.set_shader_parameter("crown_paint", paints[atlas])
	paint.set_shader_parameter("passing", passing[atlas])


func volume() -> ImageTexture3D:
	if _volume != null:
		return _volume
	var sheet := cells.x * cells.y * CELL_BYTES
	var sheets: Array[Image] = []
	for z in cells.z:
		var part := data.slice(z * sheet, (z + 1) * sheet)
		sheets.append(Image.create_from_data(cells.x, cells.y, false, Image.FORMAT_RGBA8, part))
	_volume = ImageTexture3D.new()
	_volume.create(Image.FORMAT_RGBA8, cells.x, cells.y, cells.z, false, sheets)
	return _volume


## Optical depth from a point of the mesh to the open air along a unit direction, as the shader
## reads it but without its filter. For tests and tools.
func depth(at: Vector3, way: Vector3) -> float:
	var place := Vector3i(((at - low) / cell).floor()).clamp(Vector3i.ZERO, cells - Vector3i.ONE)
	var k := (place.x + cells.x * (place.y + cells.y * place.z)) * CELL_BYTES
	var core := Vector3.ZERO
	for axis in 3:
		var v := data[k + axis] / 127.0 - 1.0
		core[axis] = v * absf(v) * RANGE
	var q := pow(data[k + 3] / 255.0, 2.0) * RANGE
	var s := core.dot(way)
	return s + sqrt(s * s + q * q)
