## Turns the shaders of the ground and of the things on it into ones that also take the small
## shadows of ContactShadows, in memory only: no file is changed. The shadow is laid on after the
## three tones, as a violet share of the light: pushed through their thresholds it would flicker.
class_name MicroShadowsCode
extends RefCounted

const INCLUDE := '#include "res://assets/art/shaders/contact_shade.gdshaderinc"\n'
const LIGHT := "void light() {"
const RAMP := HorizonShadowCode.RAMP
const START := "\n	vec3 mc_before = DIFFUSE_LIGHT;"
## What is already in shadow stays as it is. The colour is the shadow of the storybook ramp
## measured against its light.
const END := """	if (LIGHT_IS_DIRECTIONAL) {
		float mc_sun = contact_shade(FRAGCOORD.xy, VIEWPORT_SIZE, true);
		mc_sun = mix(1.0, mc_sun, ATTENUATION);
		vec3 mc_share = mix(vec3(0.42, 0.40, 0.62), vec3(1.0), mc_sun);
		DIFFUSE_LIGHT = mc_before + (DIFFUSE_LIGHT - mc_before) * mc_share;
	}
"""
## Lines only these shaders have: grass and leaves are finer than a pixel and do without.
const LEFT_OUT: Array[String] = [
	"varying float v_ear;", "uniform sampler2D leaves_tex", "blend_mix", "depth_draw_never"
]


static func fits(code: String) -> bool:
	if code.contains(INCLUDE) or not code.contains("shader_type spatial;"):
		return false
	for mark in LEFT_OUT:
		if code.contains(mark):
			return false
	return code.count(LIGHT) + code.count(RAMP) == 1


## The shader with the small shadows, or `code` untouched when it does not fit.
static func dressed(code: String) -> String:
	if not fits(code):
		return code
	code = code.replace(RAMP, _ramp())
	var from := code.find(LIGHT)
	var end := code.find("\n}", from) + 1
	code = code.insert(end, END)
	var body := from + LIGHT.length()
	if code.substr(body).begins_with(HorizonShadowCode.SEEN):
		body += HorizonShadowCode.SEEN.length()
	code = code.insert(body, START)
	return code.insert(from, INCLUDE)


## `code` without what `dressed` has added.
static func undressed(code: String) -> String:
	if not code.contains(INCLUDE):
		return code
	code = code.replace(START, "").replace(END, "").replace(INCLUDE, "")
	return code.replace(_ramp(), RAMP)


static func _ramp() -> String:
	return FileAccess.get_file_as_string(RAMP.get_slice('"', 1))
