## Turns the atlas material of a building kit GLB into the shader with close-up grain.
class_name KitSurface
extends RefCounted

const SHADER := "res://assets/art/shaders/kit_surface.gdshader"
const GRAIN := "res://assets/art/environments/materials/gorge/%s"
const MINERAL := "res://assets/art/3d/environments/hollow_plains/hp_house_kit/hp_grain_%s.png"

static var _cache: Dictionary[Material, ShaderMaterial] = {}


## The grain shader with the textures of `source`; one shared material per source.
static func from(source: BaseMaterial3D) -> ShaderMaterial:
	if _cache.has(source):
		return _cache[source]
	var made := ShaderMaterial.new()
	made.resource_name = source.resource_name
	made.shader = load(SHADER)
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
	_cache[source] = made
	return made


## A copy of a kit `material` with its albedo multiplied by `tint`, outline included.
static func tinted(material: ShaderMaterial, tint: Color) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	var before: Variant = copy.get_shader_parameter("tint")
	copy.set_shader_parameter("tint", tint if before == null else tint * (before as Color))
	return copy
