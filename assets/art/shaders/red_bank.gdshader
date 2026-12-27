// The banks of red earth of Cedar Deep (tools/blender/rocks/make_cedar_rocks.py, kind bank): the
// ground of the land laid over the model, so that a bank grows out of the painted earth round it.
// Vertex colour: R = root, G = turf, both = stone, B = light (dark in the hollows).
shader_type spatial;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

// Same pictures and metres as the ground layers red_earth, humus and cedar.
uniform sampler2D earth_paint : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf_paint : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_paint : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float earth_metres = 3.6;
uniform float turf_metres = 5.0;
uniform vec3 bark_tint = vec3(1.35, 1.12, 1.0);
uniform vec3 stone_color : source_color = vec3(0.34, 0.33, 0.37);
uniform vec3 ink_color : source_color = vec3(0.24, 0.12, 0.08);
uniform float ink_strength : hint_range(0.0, 1.0) = 0.5;

varying vec3 v_world;
varying vec3 v_normal;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

vec4 around(sampler2D paint, vec3 at, vec3 share) {
	return texture(paint, at.zy) * share.x + texture(paint, at.xz) * share.y
		+ texture(paint, at.xy) * share.z;
}

void fragment() {
	vec3 share = pow(abs(v_normal), vec3(4.0));
	share /= share.x + share.y + share.z;
	vec4 earth = around(earth_paint, v_world / earth_metres, share);
	float grain = earth.a;
	// Rain draws darker streaks down the cut; the paint of the masks frays along the grain.
	float streak = patch_wash(vec2((v_world.x + v_world.z) * 2.6, v_world.y * 0.5));
	vec3 paint = earth.rgb * (0.78 + 0.34 * streak);
	float root = smoothstep(0.35, 0.65, COLOR.r + (grain - 0.5) * 0.3);
	float turf = smoothstep(0.35, 0.65, COLOR.g + (grain - 0.5) * 0.5);
	float stone = root * turf;
	if (root > 0.0) {
		vec3 bark = around(bark_paint, v_world * vec3(1.1, 0.45, 1.1), share).rgb * bark_tint;
		paint = mix(paint, bark, root * (1.0 - stone));
	}
	if (turf > 0.0) {
		vec3 moss = around(turf_paint, v_world / turf_metres, share).rgb;
		paint = mix(paint, moss, turf * (1.0 - stone));
	}
	paint = mix(paint, stone_color * (0.7 + 0.5 * grain), stone);
	float hollow = 1.0 - smoothstep(0.35, 0.95, COLOR.b);
	paint = mix(paint, ink_color * 0.6, hollow * 0.7);
	float eye = length(VERTEX);
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float line = smoothstep(0.78, 0.94, rim) * (1.0 - smoothstep(10.0, 34.0, eye));
	ALBEDO = mix(ground_pigment(paint), ink_color, line * ink_strength);
	AO = 1.0 - hollow * 0.6;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
