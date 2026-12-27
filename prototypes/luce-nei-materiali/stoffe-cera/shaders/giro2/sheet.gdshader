// PROTOTYPE - NOT FOR PRODUCTION
// Tents, awnings, sails, banners and paper of the kit (surface M_SHEET of tools/bake_sheets.py):
// the paint is that of today (atlas times vertex colour, or a tiled cloth), the light is new.
// UV: the paint. UV2: metres along the sheet. COLOR.a: hem distance (high half, 4 mm) and other
// layers behind (low half, quarters). The two faces of a sheet are two surfaces: culling stays on.
shader_type spatial;
render_mode cull_back, specular_disabled;

#include "res://shaders/giro2/sheet.gdshaderinc"

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float relief_depth = 0.0;
uniform vec3 paint_gain = vec3(1.0);
// R: handmade paper, G: linen (tools/make_thickness.py), around one half.
uniform sampler2D thickness_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float grain_tiles = 2.6;
uniform float fibre_depth : hint_range(0.0, 3.0) = 0.0;
uniform float yarn_depth : hint_range(0.0, 3.0) = 0.4;
// Folded cloth of the edge: width (m, at most 0.05) and layers it adds.
uniform float hem_width = 0.026;
uniform float hem_layers = 2.0;
// Metres toward the sun past which something else casts the shadow.
uniform float own_reach = 0.06;
// Bamboo rings of a lantern: one every so many metres of UV2.y from the first, radius (m).
uniform float rib_every = 0.0;
uniform float rib_first = 0.0;
uniform float rib_radius = 0.003;
uniform float rib_stops : hint_range(0.0, 1.0) = 0.85;
// Paper sinks between two rings (m).
uniform float rib_sink = 0.0;

varying float other_layers;
varying float hem_distance;
varying vec3 axis_seen;

void vertex() {
	float code = floor(COLOR.a * 255.0 + 0.5);
	hem_distance = floor(code / 16.0) * 0.004;
	other_layers = mod(code, 16.0) * 0.25;
	lamp_seen = sheet_lamp_to_view(lamp_inside, VIEW_MATRIX, MODEL_MATRIX);
	axis_seen = normalize(mat3(VIEW_MATRIX) * (MODEL_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}

void fragment() {
	vec3 seen = texture(paint, UV).rgb * paint_gain * max(COLOR.rgb, vec3(0.005));
	vec2 matter = texture(thickness_map, UV2 * grain_tiles).rg - 0.5;
	float uneven = matter.r * fibre_depth + matter.g * yarn_depth;
	float edge = max(fwidth(hem_distance), 0.0008);
	float hem = 1.0 - smoothstep(hem_width - edge, hem_width + edge, hem_distance);
	// Between samples the edge of a sliver may ask for less than nothing.
	float layers = (1.0 + max(other_layers, 0.0) + hem * hem_layers) * max(1.0 + uneven, 0.2);
	if (relief_depth > 0.0) {
		NORMAL_MAP = texture(relief, UV).rgb;
		NORMAL_MAP_DEPTH = relief_depth;
	}
	ALBEDO = seen * (1.0 + uneven * 0.10);
	ROUGHNESS = 0.95;
	sheet_rib = vec2(1.0);
	vec3 down = normalize(NORMAL * dot(NORMAL, axis_seen) - axis_seen);
	float off = 0.0;
	if (rib_every > 0.0) {
		off = (fract((UV2.y - rib_first) / rib_every + 0.5) - 0.5) * rib_every;
		// Between two rings the paper hangs in, as an arc: its slope falls on a line to the middle.
		float to_middle = 1.0 - 2.0 * abs(off) / rib_every;
		NORMAL = normalize(NORMAL + down * (rib_sink * 4.0 / rib_every * to_middle * sign(off)));
	}
	LIGHT_VERTEX = sheet_shadow_point(VERTEX, NORMAL, own_reach + 0.12 * step(0.5, other_layers), VIEW_MATRIX, lamp_seen);
	sheet_lamp = lamp_seen.w > 0.0 ? sheet_lamp_light(VERTEX, LIGHT_VERTEX, lamp_seen, lamp_decay) : vec4(0.0);
	if (rib_every > 0.0 && lamp_seen.w > 0.0) {
		float slope = -dot(sheet_lamp.xyz, down) / max(-dot(sheet_lamp.xyz, NORMAL), 0.2);
		sheet_rib = sheet_rod(off, rib_radius, slope, max(0.0015, fwidth(UV2.y) * 0.7), rib_stops);
	}
	sheet_through = sheet_cross(ALBEDO, layer_thickness, layers, loose_light);
	sheet_front = sheet_kept(ALBEDO, sheet_through, front_gain);
	sheet_gap = pow(gap_share, layers);
}
