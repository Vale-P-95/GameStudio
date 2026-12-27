## PROTOTYPE - NOT FOR PRODUCTION
## Puts the relief on every kit material already in the game, and takes it off again. For the
## scripts of the shared bench: `panel.start(host)`, `panel.set_all(...)`, `panel.stop()`.
extends RefCounted

const HERE := "res://prototypes/rilievo-vero/gioco/edifici/"
const MAPS := "res://prototypes/rilievo-vero/uscita/ibrido/hollow_plains_%s_h%s.png"
const GAME_SHADER := "res://assets/art/shaders/kit_surface.gdshader"

var host: Node
var compressed := false  # BC4 and BC3, as an import would do
var made: Array[ShaderMaterial] = []
var before: Array[Shader] = []
var relief: Shader
var cut: Shader  # with the ragged outline of round pieces, see README
var textures: Dictionary = {}


## Text of a shader with its includes pasted in, so that edits show without a restart.
static func whole(path: String, seen: Dictionary = {}) -> String:
	if seen.has(path):
		return ""
	seen[path] = true
	var out := ""
	for line in FileAccess.get_file_as_string(path).split("\n"):
		if line.begins_with("#include"):
			out += whole(line.get_slice("\"", 1), seen) + "\n"
		else:
			out += line + "\n"
	return out


func picture(path: String, size: int, format: int) -> ImageTexture:
	var image := Image.load_from_file(ProjectSettings.globalize_path(path))
	if format >= 0:
		image.convert(format as Image.Format)
	if size < image.get_width():
		image.resize(size, size, Image.INTERPOLATE_TRILINEAR)
	image.generate_mipmaps()
	if compressed:
		image.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
		host.say("%s: format %d, %d KB" % [path.get_file(), image.get_format(), image.get_data_size() / 1024])
	return ImageTexture.create_from_image(image)


func start(stage: Node, horizon_size := 1024) -> void:
	host = stage
	relief = Shader.new()
	relief.code = whole(HERE + "kit_surface_relief.gdshader")
	cut = Shader.new()
	cut.code = relief.code.replace("shader_type spatial;", "shader_type spatial;\n#define KIT_CUT")
	host.say("uniforms seen: %d" % relief.get_shader_uniform_list().size())
	for kit: String in ["kit", "house"]:
		textures[kit] = [
			picture(MAPS % [kit, ""], 2048, Image.FORMAT_R8),
			picture(MAPS % [kit, "_or0"], horizon_size, Image.FORMAT_RGBA8),
			picture(MAPS % [kit, "_or1"], horizon_size, Image.FORMAT_RGBA8),
		]
	# Every kit material in the scene, copies included (soaked, tinted, inked).
	var game := load(GAME_SHADER) as Shader
	var kits: Dictionary = {}
	for m: ShaderMaterial in KitSurface._cache.values() + KitSurface._copies:
		if is_instance_valid(m) and m.shader != game and m.shader.code.contains("horizon_a"):
			m.shader = game  # left behind by a script that stopped halfway
		if is_instance_valid(m) and m.shader == game and not kits.has(m):
			kits[m] = true
	for m: ShaderMaterial in kits:
		var albedo := (m.get_shader_parameter("albedo_atlas") as Texture2D).resource_path
		var kit := "kit" if albedo.contains("hollow_plains_kit") else ("house" if albedo.contains("hollow_plains_house") else "")
		if kit == "":
			host.say("no relief for " + albedo)
			continue
		made.append(m)
		before.append(m.shader)
		m.set_shader_parameter("height_atlas", textures[kit][0])
		m.set_shader_parameter("horizon_a", textures[kit][1])
		m.set_shader_parameter("horizon_b", textures[kit][2])
	host.say("materials: %d" % made.size())


func wear(on: bool, ragged := false) -> void:
	for i in made.size():
		made[i].shader = (cut if ragged else relief) if on else before[i]


func set_all(values: Dictionary) -> void:
	for m in made:
		for key: String in values:
			m.set_shader_parameter(key, values[key])


func stop() -> void:
	wear(false)
	for m in made:
		for key in ["height_atlas", "horizon_a", "horizon_b", "relief_gain", "relief_gains", "relief_sky_least",
				"relief_soft", "relief_stone_march", "relief_steps_high", "relief_view"]:
			m.set_shader_parameter(key, null)
	made.clear()
	before.clear()
