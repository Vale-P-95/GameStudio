## Turns the atlas material of a building kit GLB into the shader with close-up grain.
class_name KitSurface
extends RefCounted

const SHADER := "res://assets/art/shaders/kit_surface.gdshader"
## Pale limestone, graded from the shared surface stone_city (source art, never imported).
const LIMESTONE_DIR := "res://assets/art/3d/environments/scrivenhold/limestone/"
const LIMESTONE := LIMESTONE_DIR + "scrivenhold_limestone_%s.webp"
const LIMESTONE_TINT := Color(0.86, 0.86, 0.9)
const GRAIN := "res://assets/art/environments/materials/gorge/%s"
const MINERAL := "res://assets/art/3d/environments/hollow_plains/hp_house_kit/hp_grain_%s.png"
## Atlas of the buildings of one land, same layout as the village one (tools land_atlas.py):
## `albedo`, and `volume` with slope, height and hollows (tools atlas_volume.py).
const LAND_ATLAS := "res://assets/art/3d/environments/%s/%s_kit/%s_kit_%s"
## Atlas of the house kit (fences, dry stone, hay) of Hollow Plains, same layout as hp_house_kit
## (tools atlas_house_kit.py).
const PLAINS_HOUSE_DIR := "res://assets/art/3d/environments/hollow_plains/hollow_plains_house/"
const PLAINS_HOUSE := PLAINS_HOUSE_DIR + "hollow_plains_house_%s"

static var _cache: Dictionary[Array, ShaderMaterial] = {}
static var _stone_tint := Vector3.ONE
static var _limestone: Dictionary[bool, StandardMaterial3D] = {}
## Weather painted on every piece of the place: x rain-worn masonry, y rime and snow.
static var _weather := Vector2.ZERO
## Copies with an outline of their own: they follow the stone of the land too.
static var _copies: Array[ShaderMaterial] = []
## Atlas every kit piece wears while a place is loaded, whatever land it comes from.
static var _place := ""


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_cache.clear()
	_copies.clear()
	_limestone.clear()


## Tints the bare stone of every kit piece, the ones already made included. Each land sets its own
## before it places anything (1, 1, 1 keeps the colour of the atlas).
static func set_stone_tint(tint: Vector3) -> void:
	_stone_tint = tint
	for made: ShaderMaterial in _cache.values() + _copies:
		made.set_shader_parameter("stone_tint", tint)


## Dresses every kit piece, the ones already made included, with the atlas of `place` (a key of
## LAND_ATLAS such as "narrows"; "" gives each piece its own back). One atlas for all the pieces
## of a place keeps the video memory where it was.
static func set_place_atlas(place: String) -> void:
	if place == _place:
		return
	_place = place
	for made: ShaderMaterial in _cache.values() + _copies:
		_dress(made)


static func _dress(made: ShaderMaterial) -> void:
	var key: Array = made.get_meta("kit_key")
	var source := key[0] as BaseMaterial3D
	var land := _place if _place != "" else String(key[1])
	var albedo: Texture2D = source.albedo_texture
	var relief: Texture2D = source.normal_texture
	var orm: Texture2D = source.roughness_texture
	# The house kit has a neutral vertex colour: it needs an atlas of its own, with brown boards.
	# Its GLB has no ORM, and the shader reads an empty one as metal.
	# A land atlas would bleach it, so in any other land it keeps the textures of its model.
	var house := albedo.resource_path.contains("hp_house_kit")
	if house and land == "hollow_plains":
		albedo = load(PLAINS_HOUSE % "albedo.png")
		relief = load(PLAINS_HOUSE % "volume.webp")
		orm = load(PLAINS_HOUSE % "orm.png")
	elif not house and land != "":
		albedo = load(LAND_ATLAS % [land, land, land, "albedo.png"])
		relief = load(LAND_ATLAS % [land, land, land, "volume.webp"])
	made.set_shader_parameter("albedo_atlas", albedo)
	made.set_shader_parameter("normal_atlas", relief)
	# The texture of a model is a plain slope map: it holds no height.
	var deep := relief != null and relief.resource_path.ends_with("volume.webp")
	made.set_shader_parameter("volume", 1.0 if deep else 0.0)
	made.set_shader_parameter("orm_atlas", orm)


## Paints the weather of a place over every kit piece, the ones already made included: `grime`
## streaks and stains the masonry, `frost` lays snow and rime (both 0..1, no texture added).
static func set_weather(grime: float, frost: float) -> void:
	_weather = Vector2(grime, frost)
	for made: ShaderMaterial in _cache.values() + _copies:
		made.set_shader_parameter("grime", grime)
		made.set_shader_parameter("frost", frost)


## Pale ashlar for facades built with their own UVs (one tile every 8 m); the vertex colour only
## shades it. `inked` adds the sepia outline of the closest level.
static func limestone(inked_too: bool) -> StandardMaterial3D:
	if not _limestone.has(inked_too):
		var made := StandardMaterial3D.new()
		made.resource_name = "M_HP_Limestone"
		made.albedo_texture = load(LIMESTONE % "albedo")
		made.albedo_color = LIMESTONE_TINT
		made.normal_enabled = true
		made.normal_texture = load(LIMESTONE % "normal")
		made.vertex_color_use_as_albedo = true
		made.roughness = 0.95
		made.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		if inked_too:
			made.next_pass = LandDressing.ink_material()
		_limestone[inked_too] = made
	return _limestone[inked_too]


## A copy of a kit `material` drawn again by `next`, such as the sepia outline.
static func inked(material: Material, next: Material) -> Material:
	var copy := material.duplicate() as Material
	copy.next_pass = next
	if copy is ShaderMaterial:
		_copies.append(copy as ShaderMaterial)
	return copy


## A copy of a kit `material` for a piece that needs values of its own, outline included. It keeps
## following the stone, the weather and the atlas of the land when it is one of the kit's.
static func copy_of(material: ShaderMaterial) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	if copy.has_meta("kit_key"):
		_copies.append(copy)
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
	made.set_shader_parameter("grime", _weather.x)
	made.set_shader_parameter("frost", _weather.y)
	made.set_meta("kit_key", key)
	_dress(made)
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
	_cache[key] = made
	return made


## A copy of a kit `material` whose timber is wet through (`amount` 0..1), outline included.
static func soaked(material: ShaderMaterial, amount: float) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	copy.set_shader_parameter("soaked", amount)
	_copies.append(copy)
	return copy


## A copy of a kit `material` that keeps off `amount` (0..1) of the snow and rime of the place.
static func swept(material: ShaderMaterial, amount: float) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	copy.set_shader_parameter("swept", amount)
	_copies.append(copy)
	return copy


## A copy of a kit `material` with its albedo multiplied by `tint`, outline included.
static func tinted(material: ShaderMaterial, tint: Color) -> ShaderMaterial:
	var copy := material.duplicate() as ShaderMaterial
	var before: Variant = copy.get_shader_parameter("tint")
	copy.set_shader_parameter("tint", tint if before == null else tint * (before as Color))
	_copies.append(copy)
	return copy
