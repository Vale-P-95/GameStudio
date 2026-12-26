## Writes the paints that LevelBlend wears during a change: the same look as the real one, minus
## the pixels that have already passed to the other level. A ShaderMaterial gives its own code; the
## code behind a StandardMaterial3D cannot be read while playing, so it is written again here from
## its settings. `tools/godot/level_check.gd` compares each twin with its paint in every land.
class_name TwinCode
extends RefCounted

const PHASE := &"swap_phase"

const DECLARATION := """
// 0 = whole. Above 0 the thing comes in: the share of its pixels already there. Below 0 it
// goes: minus the share already gone.
instance uniform float swap_phase : instance_index(11) = 0.0;

"""
const LEAVE_OUT := """
	if (swap_phase != 0.0) {
		float swap_spot = dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715));
		float swap_turn = fract(52.9829189 * fract(swap_spot));
		if (swap_phase > 0.0 ? swap_turn >= swap_phase : swap_turn < -swap_phase) {
			discard;
		}
	}
"""
const CULLS: Array[String] = ["cull_back", "cull_front", "cull_disabled"]
const DIFFUSES: Array[String] = [
	"diffuse_burley", "diffuse_lambert", "diffuse_lambert_wrap", "diffuse_toon"
]
const SHINES: Array[String] = ["specular_schlick_ggx", "specular_toon", "specular_disabled"]
const BLENDS: Array[String] = ["blend_mix", "blend_add", "blend_sub", "blend_mul"]
const FILTERS: Array[String] = [
	"filter_nearest",
	"filter_linear",
	"filter_nearest_mipmap",
	"filter_linear_mipmap",
	"filter_nearest_mipmap_anisotropic",
	"filter_linear_mipmap_anisotropic",
]
const CHANNELS: Array[String] = ["r", "g", "b", "a", "r"]
## What a StandardMaterial3D may ask for that is not written here: its level swaps at once.
const NOT_WRITTEN: Array[BaseMaterial3D.Feature] = [
	BaseMaterial3D.FEATURE_CLEARCOAT,
	BaseMaterial3D.FEATURE_ANISOTROPY,
	BaseMaterial3D.FEATURE_HEIGHT_MAPPING,
	BaseMaterial3D.FEATURE_REFRACTION,
	BaseMaterial3D.FEATURE_DETAIL,
	BaseMaterial3D.FEATURE_SUBSURFACE_SCATTERING,
]

static var _shade: ShaderMaterial


## The twin of no paint at all: for solid things that only cast a shadow.
static func shade() -> ShaderMaterial:
	if _shade == null:
		_shade = ShaderMaterial.new()
		_shade.shader = Shader.new()
		_shade.shader.code = with_phase("shader_type spatial;\nvoid fragment() {\n}\n")
	return _shade


## False for a paint whose twin would look different.
static func can_write(material: Material) -> bool:
	if material is ShaderMaterial:
		return (material as ShaderMaterial).shader != null
	var plain := material as BaseMaterial3D
	if plain == null or plain.billboard_mode != BaseMaterial3D.BILLBOARD_DISABLED:
		return false
	if plain.grow or plain.proximity_fade_enabled or plain.uv2_triplanar:
		return false
	for feature in NOT_WRITTEN:
		if plain.get_feature(feature):
			return false
	return true


## The code of a spatial shader that also leaves out the pixels of `swap_phase`.
static func with_phase(code: String) -> String:
	code = _with_its_body(code)
	var type := RegEx.create_from_string("shader_type\\s+spatial\\s*;").search(code)
	if type == null:
		return code
	code = code.insert(type.get_end(), DECLARATION)
	var body := _body_of(code)
	if body == null:
		return code + "\nvoid fragment() {" + LEAVE_OUT + "}\n"
	# Last of all: the pixels beside one that has left would lose their derivatives, and with
	# them the right size of every texture read after it.
	var from := body.get_end()
	var to := _end_of(code, from)
	var inside := code.substr(from, to - from)
	var leaving := RegEx.create_from_string("\\breturn\\s*;")
	inside = leaving.sub(inside, "{" + LEAVE_OUT + "\treturn;\n\t}", true)
	return code.substr(0, from) + inside + LEAVE_OUT + code.substr(to)


## Where the brace opened just before `from` closes. Braces in the comments do not count.
static func _end_of(code: String, from: int) -> int:
	var open := 1
	var marks := RegEx.create_from_string("//[^\\n]*|/\\*[\\s\\S]*?\\*/|[{}]")
	for mark in marks.search_all(code, from):
		if mark.get_string() == "{":
			open += 1
		elif mark.get_string() == "}":
			open -= 1
			if open == 0:
				return mark.get_start()
	return code.length()


static func _body_of(code: String) -> RegExMatch:
	return RegEx.create_from_string("void\\s+fragment\\s*\\(\\s*\\)\\s*\\{").search(code)


## Shaders that differ by one word keep their fragment in a shared file: it is copied in.
static func _with_its_body(code: String) -> String:
	if _body_of(code) != null:
		return code
	for found in RegEx.create_from_string('#include\\s+"([^"]+)"').search_all(code):
		var shared := load(found.get_string(1)) as ShaderInclude
		if shared != null and _body_of(shared.code) != null:
			return code.replace(found.get_string(), shared.code)
	return code


## The shader of a StandardMaterial3D (or ORMMaterial3D), as the engine would write it.
static func of_plain(from: BaseMaterial3D) -> String:
	var modes := PackedStringArray(
		[BLENDS[from.blend_mode], CULLS[from.cull_mode], SHINES[from.specular_mode]]
	)
	modes.append(DIFFUSES[from.diffuse_mode])
	if from.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
		modes.append("unshaded")
	elif from.shading_mode == BaseMaterial3D.SHADING_MODE_PER_VERTEX:
		modes.append("vertex_lighting")
	if from.no_depth_test:
		modes.append("depth_test_disabled")
	if from.disable_receive_shadows:
		modes.append("shadows_disabled")
	if from.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS:
		modes.append("depth_prepass_alpha")
	var edges := from.alpha_antialiasing_mode
	if edges == BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE:
		modes.append("alpha_to_coverage")
	elif edges == BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE_AND_TO_ONE:
		modes.append("alpha_to_coverage_and_one")
	var code := "shader_type spatial;\nrender_mode %s;\n" % ", ".join(modes)
	code += _uniforms(from)
	if from.uv1_triplanar:
		code += _triplanar()
	return code + _vertex(from) + _fragment(from)


## The values that `of_plain` reads, by uniform.
static func values_of(from: BaseMaterial3D) -> Dictionary[StringName, Variant]:
	var values: Dictionary[StringName, Variant] = {
		&"albedo": from.albedo_color,
		&"albedo_tex": from.albedo_texture,
		&"uv1_scale": from.uv1_scale,
		&"uv1_offset": from.uv1_offset,
		&"sharpness": from.uv1_triplanar_sharpness,
		&"roughness": from.roughness,
		&"metallic": from.metallic,
		&"specular": from.metallic_specular,
		&"scissor": from.alpha_scissor_threshold,
		&"hash_scale": from.alpha_hash_scale,
		&"edge": from.alpha_antialiasing_edge,
		&"normal_tex": from.normal_texture,
		&"normal_scale": from.normal_scale,
		&"emission": from.emission,
		&"emission_energy": from.emission_energy_multiplier,
		&"emission_tex": from.emission_texture,
		&"backlight": from.backlight,
		&"backlight_tex": from.backlight_texture,
		&"rim": from.rim,
		&"rim_tint": from.rim_tint,
		&"rim_tex": from.rim_texture,
		&"ao_light": from.ao_light_affect,
		&"fade_min": from.distance_fade_min_distance,
		&"fade_max": from.distance_fade_max_distance,
	}
	if from is ORMMaterial3D:
		values[&"orm_tex"] = from.orm_texture
	else:
		values[&"rough_tex"] = from.roughness_texture
		values[&"metal_tex"] = from.metallic_texture
		values[&"ao_tex"] = from.ao_texture
	return values


static func _uniforms(from: BaseMaterial3D) -> String:
	var how := FILTERS[from.texture_filter]
	how += ", repeat_enable" if from.texture_repeat else ", repeat_disable"
	var code := ""
	for line: String in [
		"vec4 albedo : source_color",
		"sampler2D albedo_tex : source_color, hint_default_white, " + how,
		"vec3 uv1_scale",
		"vec3 uv1_offset",
		"float sharpness",
		"float roughness",
		"float metallic",
		"float specular",
		"float scissor",
		"float hash_scale",
		"float edge",
		"sampler2D normal_tex : hint_roughness_normal, " + how,
		"float normal_scale",
		"vec4 emission : source_color",
		"float emission_energy",
		"sampler2D emission_tex : source_color, hint_default_black, " + how,
		"vec4 backlight : source_color",
		"sampler2D backlight_tex : hint_default_black, " + how,
		"float rim",
		"float rim_tint",
		"sampler2D rim_tex : hint_default_white, " + how,
		"float ao_light",
		"float fade_min",
		"float fade_max",
		"sampler2D orm_tex : hint_default_white, " + how,
		"sampler2D rough_tex : hint_default_white, " + how,
		"sampler2D metal_tex : hint_default_white, " + how,
		"sampler2D ao_tex : hint_default_white, " + how,
	]:
		code += "uniform %s;\n" % line.replace("hint_roughness_normal", "hint_normal")
	return code


static func _triplanar() -> String:
	return """
varying vec3 weights;
varying vec3 spot;

vec4 read(sampler2D from, vec3 power, vec3 at) {
	vec4 found = texture(from, at.xy) * power.z;
	found += texture(from, at.xz) * power.y;
	found += texture(from, at.zy * vec2(-1.0, 1.0)) * power.x;
	return found;
}
"""


static func _vertex(from: BaseMaterial3D) -> String:
	var code := "\nvoid vertex() {\n"
	if from.vertex_color_is_srgb:
		code += """	if (!OUTPUT_IS_SRGB) {
		COLOR.rgb = mix(
			pow((COLOR.rgb + vec3(0.055)) * (1.0 / 1.055), vec3(2.4)),
			COLOR.rgb * (1.0 / 12.92), lessThan(COLOR.rgb, vec3(0.04045)));
	}
"""
	if not from.uv1_triplanar:
		return code + "	UV = UV * uv1_scale.xy + uv1_offset.xy;\n}\n"
	var world := from.uv1_world_triplanar
	code += (
		"""	vec3 normal = %s;
	TANGENT = vec3(0.0, 0.0, -1.0) * abs(normal.x);
	TANGENT += vec3(1.0, 0.0, 0.0) * abs(normal.y);
	TANGENT += vec3(1.0, 0.0, 0.0) * abs(normal.z);
	%s
	BINORMAL = vec3(0.0, 1.0, 0.0) * abs(normal.x);
	BINORMAL += vec3(0.0, 0.0, -1.0) * abs(normal.y);
	BINORMAL += vec3(0.0, 1.0, 0.0) * abs(normal.z);
	%s
	weights = pow(abs(normal), vec3(sharpness));
	weights /= dot(weights, vec3(1.0));
	spot = %s * uv1_scale + uv1_offset;
	spot *= vec3(1.0, -1.0, 1.0);
}
"""
		% [
			"MODEL_NORMAL_MATRIX * NORMAL" if world else "NORMAL",
			(
				"TANGENT = inverse(MODEL_NORMAL_MATRIX) * normalize(TANGENT);"
				if world
				else "TANGENT = normalize(TANGENT);"
			),
			(
				"BINORMAL = inverse(MODEL_NORMAL_MATRIX) * normalize(BINORMAL);"
				if world
				else "BINORMAL = normalize(BINORMAL);"
			),
			"(MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz" if world else "VERTEX",
		]
	)
	return code


static func _fragment(from: BaseMaterial3D) -> String:
	var read := "read(%s, weights, spot)" if from.uv1_triplanar else "texture(%s, UV)"
	var code := "\nvoid fragment() {\n	vec4 seen = %s;\n" % (read % "albedo_tex")
	if from.vertex_color_use_as_albedo:
		code += "	seen *= COLOR;\n"
	code += "	ALBEDO = albedo.rgb * seen.rgb;\n	SPECULAR = specular;\n"
	if from is ORMMaterial3D:
		code += "	vec4 orm = %s;\n" % (read % "orm_tex")
		code += "	ROUGHNESS = orm.g;\n	METALLIC = orm.b;\n	AO = orm.r;\n	AO_LIGHT_AFFECT = ao_light;\n"
	else:
		var rough := CHANNELS[from.roughness_texture_channel]
		var metal := CHANNELS[from.metallic_texture_channel]
		code += "	ROUGHNESS = %s.%s * roughness;\n" % [read % "rough_tex", rough]
		code += "	METALLIC = %s.%s * metallic;\n" % [read % "metal_tex", metal]
		if from.ao_enabled:
			var shade := CHANNELS[from.ao_texture_channel]
			code += "	AO = %s.%s;\n	AO_LIGHT_AFFECT = ao_light;\n" % [read % "ao_tex", shade]
	if from.normal_enabled:
		code += (
			"	NORMAL_MAP = %s.rgb;\n	NORMAL_MAP_DEPTH = normal_scale;\n"
			% (read % "normal_tex")
		)
	if from.emission_enabled:
		var by := "*" if from.emission_operator == BaseMaterial3D.EMISSION_OP_MULTIPLY else "+"
		var glow: String = read % "emission_tex"
		code += "	EMISSION = (emission.rgb %s %s.rgb) * emission_energy;\n" % [by, glow]
	if from.backlight_enabled:
		code += "	BACKLIGHT = backlight.rgb + %s.rgb;\n" % (read % "backlight_tex")
	if from.rim_enabled:
		code += (
			"	vec2 rims = %s.xy;\n	RIM = rim * rims.x;\n	RIM_TINT = rim_tint * rims.y;\n"
			% (read % "rim_tex")
		)
	return code + _see_through(from) + "}\n"


static func _see_through(from: BaseMaterial3D) -> String:
	var code := ""
	match from.transparency:
		BaseMaterial3D.TRANSPARENCY_DISABLED:
			pass
		BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
			code = "	ALPHA = albedo.a * seen.a;\n	ALPHA_SCISSOR_THRESHOLD = scissor;\n"
		BaseMaterial3D.TRANSPARENCY_ALPHA_HASH:
			code = "	ALPHA = albedo.a * seen.a;\n	ALPHA_HASH_SCALE = hash_scale;\n"
		_:
			code = "	ALPHA = albedo.a * seen.a;\n"
	if code != "" and from.alpha_antialiasing_mode != BaseMaterial3D.ALPHA_ANTIALIASING_OFF:
		code += "	ALPHA_ANTIALIASING_EDGE = edge;\n"
		code += "	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));\n"
	if from.distance_fade_mode == BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER:
		code += """	float fade = clamp(smoothstep(fade_min, fade_max, length(VERTEX)), 0.0, 1.0);
	float fade_spot = dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715));
	if (fade < 0.001 || fade < fract(52.9829189 * fract(fade_spot))) {
		discard;
	}
"""
	return code
