## PROTOTYPE - NOT FOR PRODUCTION
## Way S1: the tessellation Terrain3D 1.1 already has, with the fixes of the study. The plugin is
## loaded only here, so the other prototypes never see it.
extends Node3D

const Land := preload("land.gd")
const PLUGIN := "res://addons/terrain_3d/terrain.gdextension"
## Metres of global displacement: the plugin stores heights in 8 bits over +-this.
const GLOBAL := 0.1
## The plugin caps the scale of a texture at 2, too little with a low GLOBAL: this lifts the unit.
const UNIT := 0.16
const SCALE_OF_CONTROL := 0.5
const PX := 2048.0

var terrain: Node3D
var _hero := Node3D.new()


func build(land: Land, args: Dictionary, camera: Camera3D) -> void:
	if not ClassDB.class_exists("Terrain3D"):
		GDExtensionManager.load_extension(PLUGIN)
	add_child(_hero)
	terrain = ClassDB.instantiate("Terrain3D")
	terrain.set("mesh_size", int(args.get("mesh", "64")))
	terrain.set("mesh_lods", 4)
	terrain.set("region_size", Land.SIZE)
	# Before anything touches the material: its shader gets the displacement only if this is on.
	terrain.set("tessellation_level", int(args.get("tess", "5")))
	add_child(terrain)
	terrain.call("set_camera", camera)
	terrain.set("clipmap_target", _hero)
	terrain.set("cast_shadows", 1 if args["cast"] == "1" else 0)
	var assets: Resource = terrain.get("assets")
	for i in land.names.size():
		assets.call("set_texture_asset", i, _asset(land, i))
	assets.call("update_texture_list")
	var maps: Array[Image] = [land.height_image(), _control(land), null]
	terrain.get("data").call("import_images", maps, Vector3.ZERO, 0.0, 1.0)
	terrain.set("displacement_scale", GLOBAL * float(args["gain"]))
	terrain.set("displacement_sharpness", 0.5)
	var material: Resource = terrain.get("material")
	material.set("auto_shader_enabled", false)
	material.set("world_background", 0)
	material.set("show_checkered", false)
	material.call("set_shader_param", "blend_sharpness", 0.6)
	if args.get("raw", "0") != "1":
		_fix_buffer(material)


func follow(at: Vector3) -> void:
	_hero.global_position = at


func _asset(land: Land, i: int) -> Resource:
	var asset: Resource = ClassDB.instantiate("Terrain3DTextureAsset")
	var colour := land.colours.get_layer_data(i)
	var height := land.reliefs.get_layer_data(i)
	colour.clear_mipmaps()
	height.clear_mipmaps()
	height.resize(colour.get_width(), colour.get_height())
	var c := colour.get_data()
	var h := height.get_data()
	for k in h.size():
		c[k * 4 + 3] = h[k]
	var packed := Image.create_from_data(
		colour.get_width(), colour.get_height(), false, Image.FORMAT_RGBA8, c
	)
	packed.generate_mipmaps()
	asset.set("name", land.names[i])
	asset.set("id", i)
	asset.set("albedo_texture", ImageTexture.create_from_image(packed))
	asset.set("normal_texture", ImageTexture.create_from_image(land.normals.get_layer_data(i)))
	asset.set("uv_scale", 1.0 / (land.tile[i] * SCALE_OF_CONTROL))
	asset.set("displacement_scale", land.depth[i] / (2.0 * GLOBAL * UNIT * land.tile[i]))
	asset.set("displacement_offset", 0.5 - Land.LEVEL[i])
	return asset


## The two strongest materials of each metre, packed as the plugin wants them.
static func _control(land: Land) -> Image:
	var bits := PackedInt32Array()
	bits.resize(Land.SIZE * Land.SIZE)
	for i in bits.size():
		var a := 0
		var b := 1
		for k in 4:
			var w := land.shares[i * 4 + k]
			if w > land.shares[i * 4 + a] or (k == 0):
				if k > 0:
					b = a
				a = k
			elif k != a and (b == a or w > land.shares[i * 4 + b]):
				b = k
		var lo := mini(a, b)
		var hi := maxi(a, b)
		var wl := float(land.shares[i * 4 + lo])
		var wh := float(land.shares[i * 4 + hi])
		var blend := int(round(255.0 * wh / maxf(wl + wh, 1.0)))
		bits[i] = (lo << 27) | (hi << 22) | (blend << 14)
	return Image.create_from_data(
		Land.SIZE, Land.SIZE, false, Image.FORMAT_RF, bits.to_byte_array()
	)


## Reads the heights at the mip a vertex stands for (the plugin takes mip 0: random spikes).
func _fix_buffer(material: Resource) -> void:
	material.set("buffer_shader_override_enabled", true)
	var shader: Shader = material.get("buffer_shader_override")
	var code := shader.code
	var read := "textureLod(_texture_array_albedo, vec3(id_uv, float(id)), 0.)"
	var definition := "void accumulate_material(const mat3 TNB"
	if not code.contains(read) or not code.contains(definition):
		push_error("suolo: the displacement buffer of the plugin changed")
		return
	var mip := "log2(%f / p_scale * id_scale * control_scale * %f) - 0.35" % [0.5, PX]
	code = code.replace(read, read.replace(" 0.)", " " + mip + ")"))
	code = code.replace(definition, "void accumulate_material(const float p_scale, const mat3 TNB")
	code = code.replace("	accumulate_material(TNB,", "	accumulate_material(p_scale, TNB,")
	code = code.replace(".y * 0.04)", ".y * %f)" % UNIT)
	var fixed := Shader.new()
	fixed.code = code
	material.set("buffer_shader_override", fixed)
	print("suolo: displacement buffer reads at the right mip")
