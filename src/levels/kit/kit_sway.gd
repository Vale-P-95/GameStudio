## Lets the light parts of a building kit piece move with the wind of the land: banners, flags,
## awnings, hanging signs, chimes, lanterns and ropes that are modelled in the solid surface.
## Which boxes of which piece move, and how, is written in data/sway/<land>.json, the format is
## in src/levels/life/README.md. Only the listed pieces wear the moving variant of their shader,
## made here from the same code: the others pay nothing and no model is exported again.
class_name KitSway
extends RefCounted

const DATA_DIR := "res://src/levels/kit/data/sway/"
const WAYS: Array[String] = ["hang", "flag", "swing", "wall", "span", "spin"]
const MAX_PARTS := 10
## Heading that stands for "free": the part follows the wind.
const FREE := 9.0
## Shaders that carry the hook `#ifdef KIT_SWAY`.
const HOOKED: Array[String] = [
	"res://assets/art/shaders/kit_surface.gdshader",
	"res://assets/art/shaders/floe_grain.gdshader",
	"res://assets/art/shaders/land_line.gdshader",
	"res://assets/art/shaders/storybook_linen.gdshader",
]

## Washing already moves by its UV: it wears the hook only where a part says `"cloth": true`.
const LINEN := "res://assets/art/shaders/storybook_linen.gdshader"

static var _parts: Dictionary = {}
static var _loaded := false
static var _shaders: Dictionary[String, Shader] = {}


## The moving parts of a piece, empty when it stands still.
static func parts_of(piece: String) -> Array:
	if not _loaded:
		_loaded = true
		for file in ResourceLoader.list_directory(DATA_DIR):
			if file.get_extension() == "json":
				var text := FileAccess.get_file_as_string(DATA_DIR + file)
				_parts.merge(JSON.parse_string(text)["pieces"])
	return _parts.get(piece, [])


## Gives the surfaces of `target` that can move the wind of the land. The box of the mesh grows by
## how far its parts travel, or they would be culled at the edge of the view.
static func dress(target: Mesh, piece: String) -> void:
	var parts := parts_of(piece)
	if target == null or parts.is_empty():
		return
	var by_box := parts.any(func(part: Dictionary) -> bool: return part.get("cloth", false))
	for i in target.get_surface_count():
		var still := target.surface_get_material(i) as ShaderMaterial
		if still == null or not still.shader.resource_path in HOOKED:
			continue
		if still.shader.resource_path == LINEN and not by_box:
			continue
		var moving := KitSurface.copy_of(still)
		_set_moving(moving, parts)
		var ink := still.next_pass as ShaderMaterial
		if ink != null and ink.shader.resource_path in HOOKED:
			ink = ink.duplicate() as ShaderMaterial
			_set_moving(ink, parts)
			moving.next_pass = ink
		target.surface_set_material(i, moving)
	if target is ArrayMesh:
		(target as ArrayMesh).custom_aabb = target.get_aabb().grow(reach_of(parts))


## Farthest a part can get from where it was modelled (m).
static func reach_of(parts: Array) -> float:
	var reach := 0.0
	for part: Dictionary in parts:
		var size := _vector(part["high"]) - _vector(part["low"])
		var turns: bool = part["way"] in ["flag", "swing", "spin"]
		reach = maxf(reach, size.length() if turns else float(part["much"]) * 2.0)
	return reach


## The variant of `shader` that moves: the same code with the hook turned on.
static func moving_shader(shader: Shader) -> Shader:
	var path := shader.resource_path
	if not _shaders.has(path):
		var made := Shader.new()
		made.code = "#define KIT_SWAY\n" + shader.code
		_shaders[path] = made
	return _shaders[path]


static func _set_moving(material: ShaderMaterial, parts: Array) -> void:
	material.shader = moving_shader(material.shader)
	var low := PackedVector4Array()
	var high := PackedVector4Array()
	var hinge := PackedVector4Array()
	for part: Dictionary in parts.slice(0, MAX_PARTS):
		var from := _vector(part["low"])
		var to := _vector(part["high"])
		var still := _vector(part["hinge"])
		var heading := FREE
		if part.has("heading"):
			heading = deg_to_rad(float(part["heading"]))
		low.append(Vector4(from.x, from.y, from.z, float(WAYS.find(part["way"]))))
		high.append(Vector4(to.x, to.y, to.z, float(part["much"])))
		hinge.append(Vector4(still.x, still.y, still.z, heading))
	KitCloth.wear_field(material, "banner")
	material.set_shader_parameter("sway_count", low.size())
	material.set_shader_parameter("sway_low", low)
	material.set_shader_parameter("sway_high", high)
	material.set_shader_parameter("sway_hinge", hinge)


static func _vector(numbers: Array) -> Vector3:
	return Vector3(float(numbers[0]), float(numbers[1]), float(numbers[2]))
