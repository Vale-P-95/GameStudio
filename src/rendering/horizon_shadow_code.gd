## Turns the shaders of a land into ones that also read the horizon shadow map, in memory only: no
## file is changed. Every edit is a piece of text added or swapped, so `unpatched` takes away just
## these pieces and leaves what others have written since (GroundMemory, TouchField).
class_name HorizonShadowCode
extends RefCounted

const INCLUDE := '#include "res://src/rendering/horizon_shadow.gdshaderinc"'
const HEAD := INCLUDE + "\nvarying float hs_value;\n\n"
const VERTEX := "void vertex() {"
const FRAGMENT := "void fragment() {"
const LIGHT := "void light() {"
const RAMP := '#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"'
## The sun's part of the three-tone light of TerrainQuality.STORYBOOK_LIGHT.
const LIT_LINE := "float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;"
const NEW_LIT_LINE := (
	"float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0)"
	+ " * (LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, hs_value) : ATTENUATION);"
)
## Late in fragment() on purpose: GroundMemory copies what comes before into its own compute
## shader, where the map cannot be read.
const LATE_LINE := "	ROUGHNESS = roughness;"
const GROUND_READ := "	hs_value = hs_lit_ground(v_vertex.xz, length(v_vertex - v_camera_pos));\n"
## First line of a patched light(): the rest of the function reads this in place of the shadow.
const SEEN := """
	float hs_seen = LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, hs_value) : ATTENUATION;
#define ATTENUATION hs_seen
"""
## Read once per corner: the grass, the leaves and the stones far away have more corners than need.
const VERTEX_READ := """
	hs_value = 1.0;
	if (!IN_SHADOW_PASS) {
		vec3 hs_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		hs_value = %s;
	}
"""
## The light Godot gives a surface that has no light() of its own (Burley and GGX), needed only to
## put the map in it: the engine shows the shadow of the sun to light() alone.
const PLAIN_LIGHT := """
void light() {
	float hs_seen = LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, hs_value) : ATTENUATION;
	float hs_nl = min(dot(NORMAL, LIGHT), 1.0);
	float hs_nv = max(abs(dot(NORMAL, VIEW)), 1e-4);
	vec3 hs_half = normalize(VIEW + LIGHT);
	float hs_front = max(hs_nl, 0.0);
	float hs_nh = clamp(dot(NORMAL, hs_half), 0.0, 1.0);
	float hs_lh = clamp(dot(LIGHT, hs_half), 0.0, 1.0);
	float hs_bend = 2.0 * hs_lh * hs_lh * ROUGHNESS - 0.5;
	float hs_diffuse = (1.0 + hs_bend * pow(1.0 - hs_nv, 5.0));
	hs_diffuse *= (1.0 + hs_bend * pow(1.0 - hs_front, 5.0)) * hs_front / PI;
	DIFFUSE_LIGHT += LIGHT_COLOR * hs_diffuse * hs_seen;
	float hs_a = ROUGHNESS * ROUGHNESS;
	float hs_d = hs_nh * hs_a;
	hs_d = hs_a / max(1.0 - hs_nh * hs_nh + hs_d * hs_d, 1e-7);
	float hs_v = 0.5 / max(mix(2.0 * hs_front * hs_nv, hs_front + hs_nv, hs_a), 1e-4);
	vec3 hs_f0 = mix(vec3(0.04), ALBEDO, METALLIC);
	float hs_f90 = clamp(dot(hs_f0, vec3(16.5)), METALLIC, 1.0);
	vec3 hs_f = hs_f0 + (hs_f90 - hs_f0) * pow(1.0 - hs_lh, 5.0);
	hs_f *= hs_front * hs_d * hs_d / PI * hs_v * SPECULAR_AMOUNT;
	SPECULAR_LIGHT += LIGHT_COLOR * hs_f * hs_seen;
}
"""
## How each shader of the lands reads the map. "mark" is a line only that shader has (a copy made
## in memory has no path to know it by), "read" what it asks, "where" the function that asks:
## large faces with few corners ask once per pixel.
const KINDS: Array[Dictionary] = [
	{
		"name": "leaves",
		"mark": "uniform sampler2D leaves_tex",
		"where": VERTEX,
		"read": "hs_lit(hs_at, 6.0, 0.3, distance(hs_at, CAMERA_POSITION_WORLD))",
	},
	{
		"name": "bark",
		"mark": "uniform sampler2D bark_tex",
		"where": VERTEX,
		"read": "hs_lit(hs_at, 6.0, 0.3, distance(hs_at, CAMERA_POSITION_WORLD))",
	},
	{
		"name": "grass",
		"mark": "varying float v_ear;",
		"where": VERTEX,
		"read": "hs_lit_ground(hs_at.xz, distance(hs_at, CAMERA_POSITION_WORLD))",
	},
	{
		"name": "stone",
		"mark": "uniform float lichen : ",
		"where": VERTEX,
		"read": "hs_lit(hs_at, 2.0, 0.5, distance(hs_at, CAMERA_POSITION_WORLD))",
	},
	{
		"name": "cliff",
		"mark": "uniform float bed_metres",
		"where": FRAGMENT,
		"read": "hs_lit(v_world, 2.0, 0.5, length(VERTEX))",
	},
	{
		"name": "soil",
		"mark": "uniform vec3 furrow_color",
		"where": FRAGMENT,
		"read": "hs_lit_ground(v_world.xz, length(VERTEX))",
	},
	{
		"name": "house",
		"mark": "uniform sampler2D albedo_atlas",
		"where": FRAGMENT,
		"read": "hs_lit(ground_at, 2.0, 0.6, length(VERTEX))",
	},
]


## True when the terrain shader still has every line this file works on, and is not patched yet.
static func fits(code: String) -> bool:
	for needed: String in [LIT_LINE, FRAGMENT, LATE_LINE, "v_vertex", "v_camera_pos"]:
		if not code.contains(needed):
			return false
	return not code.contains(INCLUDE)


## The patched terrain shader, or `code` untouched when it does not fit.
static func patched(code: String) -> String:
	if not fits(code):
		return code
	code = _with_head(code, FRAGMENT)
	var late := code.rfind(LATE_LINE)
	code = code.insert(late, GROUND_READ)
	return code.replace(LIT_LINE, NEW_LIT_LINE)


## The entry of KINDS that can patch `code`; empty when there is none.
static func kind_of(code: String) -> Dictionary:
	for kind in KINDS:
		if (
			code.contains(kind["mark"])
			and code.contains(kind["where"])
			and code.count(LIGHT) <= 1
			and code.contains("shader_type spatial;")
			and (code.contains("v_world") or not String(kind["read"]).contains("v_world"))
			and (code.contains("ground_at") or not String(kind["read"]).contains("ground_at"))
		):
			return kind
	return {}


## The shader of a thing on the land that also reads the map, or `code` untouched when it is of no
## known kind or already reads it.
static func dressed(code: String) -> String:
	var kind := kind_of(code)
	if kind.is_empty() or code.contains(INCLUDE):
		return code
	var where: String = kind["where"]
	if code.contains(LIGHT):
		code = code.replace(LIGHT, LIGHT + SEEN)
	elif code.contains(RAMP):
		code = code.replace(RAMP, _ramp())
	else:
		code += PLAIN_LIGHT
	code = code.replace(where, where + _read(kind))
	# The first function: whatever the light() of an include needs must come before it.
	var first := code.find("shader_type spatial;")
	var after := code.find("render_mode")
	if after >= 0:
		first = after
	return code.insert(code.find("\n", first) + 1, HEAD)


## `code` without any piece added here, by `patched` or by `dressed`.
static func unpatched(code: String) -> String:
	if not code.contains(INCLUDE):
		return code
	for kind in KINDS:
		code = code.replace(_read(kind), "")
	code = code.replace(GROUND_READ, "").replace(NEW_LIT_LINE, LIT_LINE)
	code = code.replace(PLAIN_LIGHT, "")
	return code.replace(_ramp(), RAMP).replace(LIGHT + SEEN, LIGHT).replace(HEAD, "")


static func _read(kind: Dictionary) -> String:
	if kind["where"] == VERTEX:
		return VERTEX_READ % kind["read"]
	return "\n\ths_value = %s;\n" % kind["read"]


static func _with_head(code: String, before: String) -> String:
	return code.replace(before, HEAD + before)


## The shared three-tone light, written out to put the map in it.
static func _ramp() -> String:
	var path := RAMP.get_slice('"', 1)
	return FileAccess.get_file_as_string(path).replace(LIGHT, LIGHT + SEEN)
