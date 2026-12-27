// PROTOTYPE - NOT FOR PRODUCTION
// Hair of Wren (with the ears and the nape, which share the surface): locks with a band of shine
// across them, painted strands brought out, and skin lit as skin.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/before/wren_surface.gdshaderinc"
#include "res://shaders/after/wren_light.gdshaderinc"

// How much the painted strands stand out from the mass of the hair.
uniform float strands : hint_range(0.0, 2.0) = 0.6;
// Set to 1 where the whole surface is hair (the loose locks).
uniform float all_hair : hint_range(0.0, 1.0) = 0.0;

void vertex() {
	v_far = flesh_far(CUSTOM0.xy, MODELVIEW_MATRIX, NORMAL, TANGENT, BINORMAL);
	v_flesh = CUSTOM0.zw;
}

void fragment() {
	vec3 colour = texture(base_tex, UV).rgb * tint.rgb;
	float value = dot(colour, vec3(0.299, 0.587, 0.114));
	// Skin is much lighter than the brown of the hair.
	float hair = max(all_hair, 1.0 - smoothstep(0.075, 0.14, value));
	v_strand_shift = clamp((value - 0.03) * 4.0, -0.1, 0.25) * hair;
	float painted = clamp(1.0 + (value - 0.033) * 12.0 * strands, 0.7, 1.25);
	// The dark cool brown of the concept (#3A2618 to #5A3E2C).
	colour = mix(natural_skin(colour), colour * painted * vec3(0.72, 0.73, 0.76), hair);
	ALBEDO = colour;
	v_albedo = colour;
	// The skin here meets the face, which has no relief: the two must be lit alike.
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(relief_tex, UV).rgb, hair);
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = mix(clamp(texture(orm_tex, UV).g * roughness, 0.52, 0.72), 0.75, hair);
	SPECULAR = mix(0.35, 0.0, hair);
	v_occlusion = 1.0;
	v_hair = hair;
	// Strands run from the crown down the head.
	vec3 down = normalize((VIEW_MATRIX * vec4(0.0, -1.0, 0.0, 0.0)).xyz);
	vec3 run = down - NORMAL * dot(down, NORMAL);
	v_strand_fade = smoothstep(0.35, 0.75, length(run));
	v_strand = normalize(run + vec3(1e-4));
	LIGHT_VERTEX = flesh_shadow_point(VERTEX, NORMAL, VIEW_MATRIX);
}
