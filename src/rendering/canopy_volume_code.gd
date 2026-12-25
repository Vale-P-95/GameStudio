## The shader of the leaves with the light of a crown that has a body (CanopyVolume). It works on
## a copy of the code at run time: no file is changed.
##
## All the work is in the vertex stage, from eight bytes of the vertex (CanopyDepth): no texture is
## read and nothing is repeated per pixel.
class_name CanopyVolumeCode
extends RefCounted

const HEAD := """
group_uniforms canopy_volume;
uniform vec3 cv_sun = vec3(0.0, 1.0, 0.0); // unit vector to the sun, in the world
uniform float cv_density = 1.0; // thickness of the crowns for the sun
uniform float cv_floor = 0.62; // sun that is left in the heart of a crown
uniform float cv_round = 0.45; // how much the crown is shaded as one body, 0 to 1
// Colour that is left deep in the shade, in linear light: green leaves go to a cold deep green,
// gold and red ones to plum.
uniform vec3 cv_cold = vec3(0.46, 0.93, 1.70);
uniform vec3 cv_plum = vec3(0.95, 0.50, 2.00);
uniform vec3 cv_sunlit = vec3(1.60, 1.55, 1.10); // on the clumps in full sun
// x = sun that gets here through the leaves, y = sky, z = 1 on a clump and 0 in a groove.
varying vec3 cv_light;

"""
const VERTEX_START := "\tVERTEX *= far_shown("
const VERTEX_CODE := """
	{
		vec3 ahead = CUSTOM0.rgb * CUSTOM0.rgb * %.1f;
		vec3 behind = CUSTOM1.rgb * CUSTOM1.rgb * %.1f;
		vec3 way = normalize(cv_sun * mat3(MODEL_MATRIX));
		float depth = dot(way * way, mix(behind, ahead, step(vec3(0.0), way)));
		vec4 around = exp(-0.6 * vec4(ahead.xz, behind.xz));
		float sky = 0.55 * exp(-0.6 * ahead.y) + 0.45 * dot(around, vec4(0.25));
		cv_light = vec3(exp(-cv_density * depth), sky, smoothstep(0.30, 0.75, CUSTOM0.a));
		// Away from the leaves: the shape of the whole crown, under the one of its clumps.
		vec3 out_of = behind - ahead;
		out_of /= max(length(out_of), 0.5);
		NORMAL = normalize(mix(NORMAL, out_of, cv_round) + vec3(0.0, 1e-4, 0.0));
	}
"""
const PAINT := "\tALBEDO = clamp(paint, 0.0, 1.0);"
const PAINT_CODE := """
	float cv_lit = clamp(cv_light.x * 0.75 + cv_light.y * 0.25, 0.0, 1.0) * mix(0.45, 1.0, cv_light.z);
	float cv_red = smoothstep(-0.05, 0.25, (paint.r - paint.g) / max(paint.r + paint.g, 1e-3));
	// Shade keeps the colour of the paint and makes it purer, then cools it.
	float cv_top = max(paint.r, max(paint.g, 1e-3));
	vec3 cv_deep = paint * mix(vec3(1.0), paint / cv_top, 0.6) * mix(cv_cold, cv_plum, cv_red);
	// Leaves paint almost no blue, so the violet of the sky must be added, not multiplied.
	cv_deep += cv_top * vec3(0.03, 0.01, 0.10);
	paint = mix(cv_deep, paint * cv_sunlit, smoothstep(0.05, 0.75, cv_lit));
	ALBEDO = clamp(paint, 0.0, 1.0);"""
const SHADE := "mix(0.18, 1.0, ATTENUATION)"
const SHADE_CODE := "mix(0.45, 1.0, ATTENUATION) * mix(cv_floor, 1.0, cv_light.x)"
const THROUGH := "* thin * 1.5 * ATTENUATION"
const AIR := "AO = mix(0.70, 1.0, open_part);"
const AIR_CODE := "AO = mix(0.55, 1.15, cv_light.y) * mix(0.8, 1.0, cv_light.z);"


## The patched code, or "" when it is not the shader of the leaves this was written for.
static func patched(code: String) -> String:
	for mark: String in [VERTEX_START, PAINT, SHADE, THROUGH, AIR, "\nvarying "]:
		if code.count(mark) < 1:
			return ""
	var deepest := CanopyDepth.DEEPEST
	var first := code.find("\nvarying ")
	code = code.insert(first, HEAD)
	code = code.replace(VERTEX_START, VERTEX_CODE % [deepest, deepest] + VERTEX_START)
	code = code.replace(PAINT, PAINT_CODE)
	code = code.replace(SHADE, SHADE_CODE)
	code = code.replace(THROUGH, THROUGH + " * cv_light.x")
	return code.replace(AIR, AIR_CODE)
