// PROTOTYPE - NOT FOR PRODUCTION
// AFTER of kit_surface (tents, awnings, sails, paper lanterns) and storybook_cloth (flags): one
// sheet whose layers come from its UV. UV = metres along the sheet, UV2 = size of the sheet (m).
shader_type spatial;
render_mode cull_disabled, specular_disabled;

#include "res://shaders/sheet_light.gdshaderinc"

uniform vec3 paint : source_color = vec3(0.90, 0.84, 0.70);
// Second dye, on every other panel.
uniform vec3 paint_second : source_color = vec3(0.90, 0.84, 0.70);
// Strips the sheet is sewn or glued from (m) and how much one lies over the next (m).
uniform float panel_width = 0.7;
uniform float panel_overlap = 0.03;
uniform float hem_width = 0.05;
uniform float hem_layers = 2.0;
// A sewn patch: centre and half size (m); half size 0 for none.
uniform vec4 patch_at = vec4(0.0);
// Rods behind the sheet, such as the bamboo rings of a lantern: every so many metres along V,
// thickness (m) and light they stop.
uniform float rib_every = 0.0;
uniform float rib_width = 0.004;
uniform float rib_stops : hint_range(0.0, 1.0) = 0.82;
// Unevenness of the matter: tiles for each metre, strength for paper and for cloth.
uniform float grain_tiles = 2.6;
uniform float fibre_depth : hint_range(0.0, 3.0) = 0.0;
uniform float yarn_depth : hint_range(0.0, 3.0) = 0.8;
// Woven threads: 1 for cloth, 0 for paper.
uniform float weave_depth : hint_range(0.0, 1.0) = 1.0;

float resolved(float phase) {
	return 1.0 - smoothstep(0.6, 2.2, fwidth(phase));
}

// 1 inside a strip that ends at `edge`, one pixel soft.
float inside(float distance_in, float edge) {
	float soft = max(fwidth(distance_in), 0.0004);
	return 1.0 - smoothstep(edge - soft, edge + soft, distance_in);
}

void fragment() {
	vec2 at = UV;
	vec2 border = min(at, UV2 - at);
	float hem = max(inside(border.x, hem_width), inside(border.y, hem_width));
	float panel = floor(at.x / panel_width);
	float along = at.x - panel * panel_width;
	float seam = panel > 0.5 ? inside(along, panel_overlap) : 0.0;
	float layers = 1.0 + max(hem * hem_layers, seam);
	if (patch_at.z > 0.0) {
		vec2 off = abs(at - patch_at.xy) - patch_at.zw;
		layers += inside(max(off.x, off.y), 0.0);
	}
	vec3 dye = mix(paint, paint_second, mod(panel, 2.0)) * COLOR.rgb;
	vec2 yarns = at * vec2(690.0, 760.0);
	float weave = sin(yarns.x) * sin(yarns.y) * min(resolved(yarns.x), resolved(yarns.y)) * 0.2;
	vec2 matter = texture(thickness_map, at * grain_tiles).rg - 0.5;
	float uneven = weave * weave_depth + matter.r * fibre_depth + matter.g * yarn_depth;
	ALBEDO = dye * (1.0 + uneven * 0.12);
	ROUGHNESS = 0.95;
	sheet_layers = layers * max(1.0 + uneven, 0.15);
	sheet_through = sheet_transmittance(dye, layer_thickness * sheet_layers);
	sheet_front = sheet_kept(dye, sheet_through);
	if (rib_every > 0.0) {
		float away = abs(fract(at.y / rib_every + 0.5) - 0.5) * rib_every;
		sheet_through *= 1.0 - rib_stops * inside(away, rib_width * 0.5);
	}
	LIGHT_VERTEX = sheet_shadow_point(VERTEX, NORMAL, VIEW_MATRIX);
	sheet_lamp_way = sheet_to_lamp(LIGHT_VERTEX, VIEW_MATRIX);
}
