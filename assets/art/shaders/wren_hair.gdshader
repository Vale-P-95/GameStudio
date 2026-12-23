// Hair of Wren (with the ears and the nape, which share the surface): locks with a band of shine
// across them, painted strands brought out, and skin lit as skin.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wren_surface.gdshaderinc"
#include "res://assets/art/shaders/wren_light.gdshaderinc"

// How much the painted strands stand out from the mass of the hair.
uniform float strands : hint_range(0.0, 2.0) = 0.7;
// Set to 1 where the whole surface is hair (the loose locks).
uniform float all_hair : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec3 colour = texture(base_tex, UV).rgb * tint.rgb;
	float value = dot(colour, vec3(0.299, 0.587, 0.114));
	// Skin is much lighter than the brown of the hair.
	float hair = max(all_hair, 1.0 - smoothstep(0.075, 0.14, value));
	v_strand_shift = clamp((value - 0.03) * 4.0, -0.1, 0.25) * hair;
	float painted = clamp(1.0 + (value - 0.033) * 12.0 * strands, 0.68, 1.3);
	// Toward the warm brown of the concept (#3A2618 to #5A3E2C).
	colour = mix(colour, colour * painted * vec3(1.0, 0.99, 0.97), hair);
	ALBEDO = colour;
	v_albedo = colour;
	NORMAL_MAP = texture(relief_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = max(texture(orm_tex, UV).g * roughness, mix(0.55, 0.62, hair));
	SPECULAR = mix(0.35, 0.2, hair);
	v_occlusion = 1.0;
	v_hair = hair;
	// Strands run from the crown down the head.
	vec3 down = normalize((VIEW_MATRIX * vec4(0.0, -1.0, 0.0, 0.0)).xyz);
	v_strand = normalize(down - NORMAL * dot(down, NORMAL) + vec3(1e-4));
}
