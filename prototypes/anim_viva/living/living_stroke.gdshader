// The smear as a painted stroke: a second copy of the mesh, drawn only where a
// part moves fast, in the creature's own colour drying into sepia ink. The body
// under it stays whole.
shader_type spatial;
render_mode cull_disabled, blend_mix, unshaded, depth_draw_never;

#include "living_motion.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 albedo_tint : source_color = vec4(1.0);
uniform vec3 ink_color : source_color = vec3(0.16, 0.09, 0.06);
uniform float opacity : hint_range(0.0, 1.0) = 0.85;

varying float along;
varying vec3 rest_point;

void vertex() {
	vec3 still = VERTEX;
	vec3 n = NORMAL;
	rest_point = still;
	living_deform(VERTEX, n, BONE_INDICES, BONE_WEIGHTS, VERTEX_ID);
	along = living_stroke(VERTEX, still, n, BONE_INDICES, BONE_WEIGHTS, VERTEX_ID);
}

void fragment() {
	if (along < 0.04) {
		discard;
	}
	// Dry brush: gaps open toward the tip.
	float grain = living_noise(rest_point * streak_density * 2.7);
	if (grain < smoothstep(0.35, 1.0, along) * 0.8) {
		discard;
	}
	vec3 paint = texture(albedo_map, UV).rgb * albedo_tint.rgb * 0.8;
	ALBEDO = mix(paint, ink_color, smoothstep(0.1, 0.8, along));
	ALPHA = opacity * smoothstep(0.04, 0.25, along) * (1.0 - 0.6 * smoothstep(0.6, 1.0, along));
}
