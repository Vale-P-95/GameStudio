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
	"glow": ["", "", 1.0, 0.0, Color(1.0, 0.68, 0.3)],
	"water": ["", "", 0.2, 0.0, Color(0.66, 0.78, 0.74, 0.75)],
}

static var _materials: Dictionary[String, StandardMaterial3D] = {}


## A new instance of the model `piece`, painted and with the thin sepia outline.
static func create(piece: String) -> Node3D:
	var model: Node3D = (load(MODELS % piece) as PackedScene).instantiate()
	model.name = piece.to_pascal_case()
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var named := part.mesh.surface_get_material(i)
			if named != null and LOOKS.has(named.resource_name):
				part.set_surface_override_material(i, material(named.resource_name))
	return model


## The shared material behind one material name of the models.
static func material(look: String) -> StandardMaterial3D:
	if not _materials.has(look):
		var entry: Array = LOOKS[look]
		var paint := StandardMaterial3D.new()
		paint.resource_name = look
		if entry[0] != "":
			paint.albedo_texture = load(PAINT % entry[0])
			paint.normal_enabled = true
			paint.normal_texture = load(PAINT % entry[1])
		paint.roughness = entry[2]
		paint.metallic = entry[3]
		paint.albedo_color = entry[4]
		# Flat colours: the lit windows shine, the falling water lets light through; no ink on them.
		if look == "glow":
			paint.emission_enabled = true
			paint.emission = entry[4]
			paint.emission_energy_multiplier = 1.6
		elif look == "water":
			paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		elif look != "leaf" and look != "pool":
			paint.next_pass = LandDressing.ink_material()
		_materials[look] = paint
	return _materials[look]
