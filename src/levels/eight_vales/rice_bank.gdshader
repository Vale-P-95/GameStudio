// The earth on top of the terrace walls, after the plate eight-vales-1-rocce-terreni: a rim of wet
// mud pressed by hand on the side of the water, turf on the side of the wall.
// Vertex colour: R = share of mud, G = wet (0 dry, 1 at the water), B = shade of what lies behind
// the stones.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

uniform sampler2D turf_albedo : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D mud_albedo : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D mud_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform vec3 turf_tint = vec3(0.80, 0.90, 0.80);
uniform vec3 mud_tint = vec3(1.0);
uniform float turf_metres = 4.0;
uniform float mud_metres = 2.6;

void fragment() {
	vec4 turf = texture(turf_albedo, UV / turf_metres);
	vec4 mud = texture(mud_albedo, UV / mud_metres);
	float edge = patch_noise(UV * vec2(1.7, 3.1)) * 0.6 + patch_noise(UV * 7.0) * 0.4;
	float share = smoothstep(0.38, 0.62, COLOR.r + (edge - 0.5) * 0.7 + (mud.a - turf.a) * 0.25);
	vec3 paint = mix(turf.rgb * turf_tint, mud.rgb * mud_tint, share);
	// The roots of the turf throw a dark line on the bare earth.
	paint *= 1.0 - 0.35 * share * (1.0 - smoothstep(0.60, 0.85, COLOR.r + (edge - 0.5) * 0.7));
	paint *= mix(1.0, 0.62, COLOR.g);
	ALBEDO = ground_pigment(paint) * mix(1.0, 0.22, COLOR.b);
	vec2 bump = (texture(mud_normal, UV / mud_metres).rg * 2.0 - 1.0) * share;
	NORMAL = normalize(NORMAL + TANGENT * bump.x * 0.8 + BINORMAL * bump.y * 0.8);
	ROUGHNESS = mix(0.95, 0.35, COLOR.g * share);
	SPECULAR = 0.4 * COLOR.g * share;
}
