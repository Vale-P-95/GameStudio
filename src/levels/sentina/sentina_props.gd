## Models of La Sentina (tools/blender/sentina_mechanisms.py) dressed with the shared 4K surfaces:
## the GLB files carry only the names of their materials, so no texture is stored twice.
class_name SentinaProps
extends RefCounted

const MODELS := "res://assets/art/3d/environments/sentina/%s.glb"
## Copies of the shared surfaces (Godot skips their folder), one set for all the models.
const PAINT := "res://assets/art/3d/environments/sentina/textures/sentina_%s.jpg"
## Material name in the GLB -> painted colour, its normal map, roughness, metal and tint.
const LOOKS := {
	"wood_salt": ["wood", "wood_normal", 0.95, 0.0, Color(0.74, 0.6, 0.47)],
	"wood_salt_scuro": ["wood_dark", "wood_normal", 0.9, 0.0, Color.WHITE],
	"wood_salt_muschio": ["wood_moss", "wood_normal", 0.95, 0.0, Color.WHITE],
	"iron_worn_nero": ["iron_black", "iron_normal", 0.65, 0.6, Color.WHITE],
	"iron_worn_ruggine": ["iron_rust", "iron_normal", 0.75, 0.5, Color.WHITE],
	"rope": ["rope", "rope_normal", 1.0, 0.0, Color.WHITE],
	"ashlar": ["ashlar", "ashlar_normal", 0.95, 0.0, Color.WHITE],
	"ashlar_moss": ["ashlar_moss", "ashlar_moss_normal", 0.95, 0.0, Color.WHITE],
	# The concepts paint the crag violet in its shadows.
	"rock": ["rock", "rock_normal", 1.0, 0.0, Color.WHITE],
	"thatch": ["thatch", "thatch_normal", 1.0, 0.0, Color.WHITE],
	"turf": ["turf", "thatch_normal", 1.0, 0.0, Color.WHITE],
	"plaster": ["plaster", "plaster_normal", 0.95, 0.0, Color.WHITE],
	"cloth_sage": ["cloth", "cloth_normal", 1.0, 0.0, Color(0.82, 0.9, 0.62)],
	"cloth_rust": ["cloth", "cloth_normal", 1.0, 0.0, Color(0.86, 0.52, 0.34)],
	"pool": ["", "", 0.1, 0.2, Color(0.1, 0.2, 0.2)],
	"leaf": ["", "", 1.0, 0.0, Color(0.27, 0.36, 0.13)],
	"dark": ["", "", 1.0, 0.0, Color(0.05, 0.04, 0.05)],
	"glow": ["", "", 1.0, 0.0, Color(1.0, 0.56, 0.2)],
	# Leaded windows, grates and skylights of plates 319 and 324, and the dark rock of the crag.
	"glass_violet": ["", "", 0.25, 0.0, Color(0.55, 0.43, 0.9)],
	"daylight": ["", "", 0.9, 0.0, Color(0.85, 0.91, 0.98)],
	"rock_grey": ["rock", "rock_normal", 0.92, 0.0, Color(0.46, 0.56, 0.5)],
	"water": ["", "", 0.2, 0.0, Color(0.66, 0.78, 0.74, 0.75)],
	# The exterior (tools/blender/sentina_exterior.py), after plates 322, 329 and 330.
	"ashlar_cool": ["ashlar", "ashlar_normal", 0.95, 0.0, Color(1.08, 1.03, 0.96)],
	"thatch_old": ["thatch", "thatch_normal", 1.0, 0.0, Color(0.7, 0.86, 0.68)],
	"straw_dark": ["thatch", "thatch_normal", 1.0, 0.0, Color(0.44, 0.52, 0.45)],
	"bark_dead": ["wood_dark", "wood_normal", 0.95, 0.0, Color(0.6, 0.7, 0.78)],
	"plaster_2s": ["plaster", "plaster_normal", 0.95, 0.0, Color(0.54, 0.46, 0.37)],
	"crag": ["rock", "rock_normal", 0.9, 0.0, Color(1.05, 1.02, 0.78)],
	"crag_deep": ["rock", "rock_normal", 0.85, 0.0, Color(0.66, 0.6, 0.72)],
	"crag_grey": ["rock", "rock_normal", 0.9, 0.0, Color(1.0, 0.98, 0.78)],
	"moss": ["turf", "thatch_normal", 1.0, 0.0, Color(0.55, 0.68, 0.48)],
	"banner_sage": ["", "", 0.95, 0.0, Color(0.42, 0.52, 0.3)],
	"cream": ["", "", 0.95, 0.0, Color(0.8, 0.77, 0.58)],
	# The harbour gate and the stair tower (plates 329 and 330).
	"brick": ["brick", "brick_normal", 0.95, 0.0, Color(0.6, 0.38, 0.35)],
	"slate": ["slate", "slate_normal", 0.8, 0.0, Color(0.86, 0.92, 1.0)],
	"copper": ["iron_black", "iron_normal", 0.7, 0.3, Color(0.75, 1.5, 1.25)],
	"stone_warm": ["ashlar", "ashlar_normal", 0.92, 0.0, Color(1.26, 1.18, 1.06)],
	"oak_silver": ["wood", "wood_normal", 0.95, 0.0, Color(0.62, 0.76, 0.84)],
	# In the sun the damp blocks are the same stone with a green breath, not dark patches.
	"ashlar_lichen": ["ashlar", "ashlar_moss_normal", 0.95, 0.0, Color(0.88, 0.93, 0.74)],
	"plaster_day": ["plaster", "plaster_normal", 0.95, 0.0, Color(0.7, 0.61, 0.48)],
	"oak_dark": ["wood_dark", "wood_normal", 0.9, 0.0, Color(0.72, 0.66, 0.62)],
	# Blossoms of the arcade in the yard (plate 329).
	"petal_white": ["", "", 0.9, 0.0, Color(0.93, 0.91, 0.84)],
	"petal_blue": ["", "", 0.9, 0.0, Color(0.36, 0.45, 0.82)],
	# The painted shields of plate 310.
	"sotto_scudo_1": ["scudo_1", "", 0.8, 0.0, Color.WHITE],
	"sotto_scudo_2": ["scudo_2", "", 0.8, 0.0, Color.WHITE],
	"sotto_scudo_3": ["scudo_3", "", 0.8, 0.0, Color.WHITE],
	"sotto_scudo_4": ["scudo_4", "", 0.8, 0.0, Color.WHITE],
	"sotto_scudo_5": ["scudo_5", "", 0.8, 0.0, Color.WHITE],
	"ivy": ["ivy", "", 1.0, 0.0, Color(0.95, 1.0, 0.9)],
	"willow": ["willow", "", 1.0, 0.0, Color(0.92, 0.98, 0.95)],
	"cattail": ["cattail", "", 1.0, 0.0, Color(0.85, 0.9, 0.85)],
}
## Painted cards with transparency (leaves): their pictures are PNG files next to the surfaces.
const CARDS: Array[String] = ["ivy", "willow", "cattail"]
## Cloth and straw made of single sheets, seen from both sides.
const TWO_SIDED: Array[String] = ["thatch_old", "straw_dark", "plaster_2s", "banner_sage", "cream"]
## Rock painted in world space, stretched upright so that the crag shows vertical strata (metres
## covered by one tile).
const STRATA: Array[String] = ["crag", "crag_deep", "crag_grey", "rock_grey"]
const STRATA_TILE := Vector3(4.0, 13.0, 4.0)
## Looks without the ink line: flat colours and thin sheets.
const NO_INK: Array[String] = [
	"leaf",
	"petal_white",
	"petal_blue",
	"pool",
	"water",
	"glow",
	"glass_violet",
	"daylight",
	"ivy",
	"willow",
	"cattail",
	"banner_sage",
	"cream",
	"moss",
	"straw_dark"
]

## Models with a living fire on their embers: its place, width and height, and depth of the coals.
const FIRES := {
	"hearth": [Vector3(0.0, 0.3, 0.75), Vector2(1.5, 1.15), 0.5],
	"brazier": [Vector3(0.0, 1.2, 0.0), Vector2(0.55, 0.62), 0.3],
	"west_fire_bowl": [Vector3(0.0, 0.76, 0.0), Vector2(0.8, 0.7), 0.45],
	"dormitorio_fire": [Vector3(0.0, 0.74, 0.0), Vector2(0.75, 0.6), 0.45],
	"east_reed_brazier": [Vector3(0.0, 0.98, 0.0), Vector2(0.5, 0.6), 0.28],
}
## Beyond this the flames are not drawn (m).
const FIRE_SEEN_FROM := 60.0
## Looks that shine by themselves, and how strongly.
const EMISSIVE: Dictionary[String, float] = {"glow": 1.4, "glass_violet": 0.9, "daylight": 1.2}
## A beam of light: added on what is behind it, soft towards its silhouette, never inked.
const SHAFT_CODE := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform vec3 tint : source_color = vec3(0.75, 0.82, 0.9);
uniform float strength = 0.11;
// Thins the beam towards the floor, for the sides of a CylinderMesh (UV.y from 0 to 0.5).
uniform float fade = 0.0;

void fragment() {
	float edge = pow(abs(dot(NORMAL, VIEW)), 2.5);
	float near = clamp(-VERTEX.z / 3.0, 0.0, 1.0);
	ALBEDO = tint;
	ALPHA = strength * edge * near * (1.0 - fade * clamp(UV.y * 2.0, 0.0, 1.0));
}
"""

static var _materials: Dictionary[String, Material] = {}


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_materials.clear()


## A new instance of the model `piece`, painted and with the thin sepia outline.
static func create(piece: String) -> Node3D:
	var model: Node3D = (load(MODELS % piece) as PackedScene).instantiate()
	model.name = piece.to_pascal_case()
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var named := part.mesh.surface_get_material(i)
			if named == null:
				continue
			if named.resource_name == "shaft":
				part.set_surface_override_material(i, material("shaft"))
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif LOOKS.has(named.resource_name):
				part.set_surface_override_material(i, material(named.resource_name))
	if FIRES.has(piece):
		model.add_child(_fire(FIRES[piece]))
	return model


static func _fire(entry: Array) -> HearthFire:
	var fire := HearthFire.new()
	fire.position = entry[0]
	fire.size = entry[1]
	fire.depth = entry[2]
	fire.with_haze = false
	fire.seen_from = FIRE_SEEN_FROM
	fire.seed_from_place = true
	return fire


## The shared material behind one material name of the models.
static func material(look: String) -> Material:
	if look == "shaft" and not _materials.has(look):
		var shader := Shader.new()
		shader.code = SHAFT_CODE
		var beam := ShaderMaterial.new()
		beam.resource_name = look
		beam.shader = shader
		_materials[look] = beam
	if not _materials.has(look):
		var entry: Array = LOOKS[look]
		var paint := StandardMaterial3D.new()
		paint.resource_name = look
		if look in CARDS:
			paint.albedo_texture = load((PAINT % entry[0]).replace(".jpg", ".png"))
			paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			paint.alpha_scissor_threshold = 0.45
			paint.cull_mode = BaseMaterial3D.CULL_DISABLED
			# Light comes through the leaves, or the far side of a willow turns black.
			paint.backlight_enabled = true
			paint.backlight = Color(0.35, 0.4, 0.22)
		elif entry[0] != "":
			paint.albedo_texture = load(PAINT % entry[0])
			if entry[1] != "":
				paint.normal_enabled = true
				paint.normal_texture = load(PAINT % entry[1])
		paint.roughness = entry[2]
		paint.metallic = entry[3]
		paint.albedo_color = entry[4]
		if look in TWO_SIDED:
			paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		if look in STRATA:
			paint.normal_scale = 1.8
			paint.uv1_triplanar = true
			paint.uv1_world_triplanar = true
			paint.uv1_scale = Vector3.ONE / STRATA_TILE
		# Flat colours: the lit windows shine, the falling water lets light through; no ink on them.
		if EMISSIVE.has(look):
			paint.emission_enabled = true
			paint.emission = entry[4]
			paint.emission_energy_multiplier = EMISSIVE[look]
		elif look == "water":
			paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		if not look in NO_INK:
			paint.next_pass = LandDressing.ink_material()
		_materials[look] = paint
	return _materials[look]
