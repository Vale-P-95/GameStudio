## Turns the atlas material of a building kit GLB into the shader with close-up grain.
class_name KitSurface
extends RefCounted

const SHADER := "res://assets/art/shaders/kit_surface.gdshader"
const GRAIN := "res://assets/art/environments/materials/gorge/%s"
const MINERAL := "res://assets/art/3d/environments/hollow_plains/hp_house_kit/hp_grain_%s.png"
## Atlas of the buildings of one land, same layout as the village one (tools land_atlas.py).
const LAND_ATLAS := "res://assets/art/3d/environments/%s/%s_kit/%s_kit_%s.png"

static var _cache: Dictionary[Array, ShaderMaterial] = {}
static var _stone_tint := Vector3.ONE
## Copies with an outline of their own: they follow the stone of the land too.
static var _copies: Array[ShaderMaterial] = []


## Tints the bare stone of every kit piece, the ones already made included. Each land sets its own
## before it places anything (1, 1, 1 keeps the colour of the atlas).
static func set_stone_tint(tint: Vector3) -> void:
	_stone_tint = tint
	for made: ShaderMaterial in _cache.values() + _copies:
		made.set_shader_parameter("stone_tint", tint)


## A copy of a kit `material` drawn again by `next`, such as the sepia outline.
static func inked(material: Material, next: Material) -> Material:
	var copy := material.duplicate() as Material
	copy.next_pass = next
	if copy is ShaderMaterial:
		_copies.append(copy as ShaderMaterial)
	return copy


## The grain shader with the textures of `source`; one shared material per source. `land` picks
## the atlas of that land ("" keeps the one of the model).
static func from(source: BaseMaterial3D, land := "") -> ShaderMaterial:
	var key := [source, land]
	if _cache.has(key):
		return _cache[key]
	var made := ShaderMaterial.new()
	made.resource_name = source.resource_name
	made.shader = load(SHADER)
	made.set_shader_parameter("stone_tint", _stone_tint)
	made.set_shader_parameter("albedo_atlas", source.albedo_texture)
	made.set_shader_parameter("normal_atlas", source.normal_texture)
	if source.roughness_texture != null:
		made.set_shader_parameter("orm_atlas", source.roughness_texture)
	if source.emission_enabled:
		made.set_shader_parameter("glow_atlas", source.emission_texture)
		made.set_shader_parameter("glow_colour", source.emission)
		made.set_shader_parameter("glow_energy", source.emission_energy_multiplier)
	for pair: Array in [["wood", "bark_grain"], ["straw", "reed"]]:
		made.set_shader_parameter(
			"%s_grain" % pair[0], load(GRAIN % ("%s_detail_albedo.webp" % pair[1]))
		)
		made.set_shader_parameter(
			"%s_relief" % pair[0], load(GRAIN % ("%s_detail_normal_rough.webp" % pair[1]))
		)
	made.set_shader_parameter("mineral_grain", load(MINERAL % "albedo"))
	made.set_shader_parameter("mineral_relief", load(MINERAL % "normal"))
	if land != "":
		made.set_shader_parameter("albedo_atlas", load(LAND_ATLAS % [land, land, land, "albedo"]))
		made.set_shader_parameter("normal_atlas", load(LAND_ATLAS % [land, land, land, "relief"]))
	_cache[key] = made
	return made


## A copy of a kit `material` with its albedo multiplied by `tint`, outline included.
static func tinted(material: ShaderMaterial, tint: Color) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	var before: Variant = copy.get_shader_parameter("tint")
	copy.set_shader_parameter("tint", tint if before == null else tint * (before as Color))
	return copy
