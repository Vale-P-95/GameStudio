## Turns the live shaders of the grass and of the terrain into ones that also read the shade field
## of the meadow (see MeadowShade). It works on their code at run time: no file is changed, and
## what is added can be taken out again even when another technique has patched the same code.
class_name MeadowShadeCode
extends RefCounted

const INCLUDE := '#include "res://src/rendering/meadow_shade.gdshaderinc"\n'
const VERTEX := "void vertex() {"
const FRAGMENT := "void fragment() {"
const GRASS_HEAD := (
	INCLUDE
	+ "varying float ms_relief_here;\nvarying vec3 ms_lean;\nvarying float ms_mass;\n"
	+ "varying float ms_own;\n\n"
)
const GROUND_HEAD := INCLUDE + "varying float ms_left;\n\n"
## The lines of storybook_grass.gdshader this file works on, and what follows each of them.
const REST := "vec3 world = rest;"
const GROWN := """
		vec2 ms_foot = (MODEL_MATRIX * vec4(UV.x, 0.0, UV.y, 1.0)).xz;
		float ms_away = distance(root, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
		if (ms_shown(ms_away) > 0.0) {
			vec3 ms_shape_here = ms_tuft(ms_foot, ms_away);
			world.y = root.y + (rest.y - root.y) * ms_shape_here.z;
			// The blades of a tuft open outward: the hollows between two of them stay clear.
			// What is fading out only sinks: pushed aside while flat, it would float as a dash.
			vec2 ms_open = clamp(ms_shape_here.xy, -0.8, 0.8) * ms_splay * shown * shown;
			world.xz -= ms_open * (world.y - root.y);
			ms_lean = (VIEW_MATRIX * vec4(-ms_shape_here.x, 0.0, -ms_shape_here.y, 0.0)).xyz;
			ms_mass = ms_shown(ms_away) * ms_together;
			float ms_tall = max(world.y - root.y, 0.0);
			// A tuft takes its light as one mass: the foot of a blade is only a little darker.
			ms_tall *= mix(1.0 / max(COLOR.r, 0.25), 1.0, ms_depth);
			ms_relief_here = ms_relief(ms_foot, ms_tall, ms_away);
			ms_relief_here *= ms_shown(ms_away) * ms_blade_shade;
			float ms_dot = 2.0 * ms_away / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
			ms_own = mix(1.0, ms_there(ms_away, ms_dot), ms_shown(ms_away));
			// The normal of a blade leans to the way it bows, so its edges are square to that.
			float ms_edge = COLOR.a * 2.0 - 1.0;
			if (abs(ms_edge) > 0.02 && !IN_SHADOW_PASS) {
				vec3 ms_bow = normalize(vec3(-NORMAL.z, 0.0, NORMAL.x));
				vec2 ms_half = (mat3(MODEL_MATRIX) * ms_bow).xz * ms_edge * EDGE_SPAN;
				vec2 ms_sight = ms_foot - MAIN_CAM_INV_VIEW_MATRIX[3].xz;
				world.xz += ms_widened(ms_half, ms_sight, ms_dot) * shown * ms_shown(ms_away);
			}
		}"""
const NO_WAVE := "	v_wave = 0.0;"
const NEUTRAL := "\n	ms_relief_here = 0.0;\n	ms_lean = vec3(0.0);\n	ms_mass = 0.0;\n	ms_own = 1.0;"
const NORMAL_LINE := "NORMAL = FRONT_FACING ? NORMAL : -NORMAL;"
## The blades of one tuft share its light, as one mass: each keeps only a little of its own side.
const TURNED := """
	vec3 ms_up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	NORMAL = normalize(mix(NORMAL, normalize(ms_up + ms_lean * ms_turn), ms_mass));"""
## Fewer differences from blade to blade, so that the masses are read first.
const GRAIN := "paint *= 0.86 + 0.28 * fract(v_tone * 13.0);"
const CALMED := """
	paint /= mix(1.0, 0.86 + 0.28 * fract(v_tone * 13.0), ms_mass * ms_calm);
	// Pale heads and dark feet thinner than a pixel flicker as one walks: they lean to the colour
	// of the tuft, the heads everywhere and the rest as it goes away.
	float ms_blur = max(v_ear * ms_ears, smoothstep(6.0, 30.0, -VERTEX.z) * ms_far);
	paint = mix(paint, mix(blade, tip_color, 0.35), ms_mass * ms_blur);
	paint *= mix(ms_behind, vec3(1.0), ms_own);"""
const SKY := "AO = mix(0.45, 1.0, smoothstep(0.0, 0.6, v_height));"
const SKY_SHADED := """
	AO = mix(AO, 1.0, ms_mass * ms_calm * 0.6) * (1.0 - 0.45 * ms_hollowness(ms_relief_here));
	float ms_deep = ms_hollowness(ms_relief_here);
	float ms_grey = dot(ALBEDO, vec3(0.30, 0.55, 0.15));
	ALBEDO = mix(ALBEDO, ms_grey * vec3(1.02, 0.74, 1.24), ms_deep * ms_deep * ms_violet);"""
## The sun on the blades, moved from the hollows to the tops. In the shadow of a tree nothing moves.
const TONE := "vec3 tone = mix(mix(shadow_tint, mid_tint, t1), light_tint, t2);"
const TONED := """
	vec3 ms_moved_here = ms_level * ms_moved(ms_relief_here);
	float ms_sunlit = LIGHT_IS_DIRECTIONAL ? step(0.001, ms_mass) * ATTENUATION : 0.0;
	tone *= mix(vec3(1.0), ms_moved_here, ms_sunlit);"""
const SHADED := "\n	lit *= LIGHT_IS_DIRECTIONAL ? ms_left : 1.0;"
const GLOW := "* glow * ATTENUATION * v_height;"
const GLOW_SHADED := """
	through *= LIGHT_IS_DIRECTIONAL ? max(1.0 + 0.6 * ms_relief_here, 0.1) : 1.0;"""
## The terrain: the start of the line that finds the sun, whoever changed the rest of it.
const GROUND_LIT := "float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28"
## Late in fragment() on purpose, like the one of HorizonShadowCode: GroundMemory copies what comes
## before into its own compute shader.
const LATE_LINE := "	ROUGHNESS = roughness;"
const GROUND_READ := """
	ms_left = 1.0;
	float ms_away = length(v_vertex - v_camera_pos);
	if (ms_ground_shown(ms_away) > 0.0) {
		ms_left = mix(1.0, ms_sun(v_vertex.xz, 0.0, ms_away), ms_ground_shown(ms_away) * ms_ground_shade);
	}
"""


static func fits_grass(code: String) -> bool:
	for needed: String in [VERTEX, REST, NO_WAVE, GRAIN, NORMAL_LINE, SKY, TONE, GLOW]:
		if code.count(needed) != 1:
			return false
	return not code.contains(INCLUDE)


static func fits_ground(code: String) -> bool:
	for needed: String in [FRAGMENT, GROUND_LIT, LATE_LINE]:
		if code.count(needed) != 1:
			return false
	return (
		code.contains("v_vertex") and code.contains("v_camera_pos") and not code.contains(INCLUDE)
	)


## The grass shader that follows the tufts, or `code` untouched when it does not fit.
static func grass(code: String) -> String:
	if not fits_grass(code):
		return code
	code = code.replace(VERTEX, GRASS_HEAD + VERTEX)
	for pair: Array in [
		[NO_WAVE, NEUTRAL],
		[REST, GROWN.replace("EDGE_SPAN", "%.3f" % GrassMeshes.EDGE_SPAN)],
		[GRAIN, CALMED],
		[NORMAL_LINE, TURNED],
		[SKY, SKY_SHADED],
		[TONE, TONED],
		[GLOW, GLOW_SHADED]
	]:
		code = code.replace(pair[0], pair[0] + pair[1])
	return code


## The terrain shader that lies in the shade of the grass, or `code` untouched.
static func ground(code: String) -> String:
	if not fits_ground(code):
		return code
	code = code.replace(FRAGMENT, GROUND_HEAD + FRAGMENT)
	code = code.insert(code.rfind(LATE_LINE), GROUND_READ)
	var end := code.find("\n", code.find(GROUND_LIT))
	return code.insert(end, SHADED)


## Takes out of the terrain shader only what `ground` has put in.
static func without_ground(code: String) -> String:
	for added: String in [GROUND_HEAD, GROUND_READ, SHADED]:
		code = code.replace(added, "")
	return code
