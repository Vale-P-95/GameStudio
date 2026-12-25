// Tents, awnings, sails, banners and paper of the building kit (surface M_SHEET of the companion
// models, LightInCloth): the paint and the weather are those of kit_surface.gdshader, the light
// goes through the matter (kit_sheet_light.gdshaderinc).
// UV: the paint, in the cell of the atlas it has today. UV2: metres along the sheet. COLOR.a: hem
// and other layers (sheet_decode). The two faces of a sheet are two sets of triangles, so culling
// stays on. Dry and wet weather: cloth does not take the wetness of the paving, as today.
shader_type spatial;
render_mode cull_back, specular_disabled;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/kit_sheet_light.gdshaderinc"

// Same names as kit_surface: KitSurface dresses, tints and weathers both.
uniform sampler2D albedo_atlas : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_atlas : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float grime : hint_range(0.0, 1.0) = 0.0;
uniform float frost : hint_range(0.0, 1.0) = 0.0;
uniform vec3 paint_gain = vec3(1.0);
// The palest paints of the game send back more than a sheet that also lets light through can.
uniform float paint_share : hint_range(0.5, 1.0) = 1.0;
uniform float relief_depth : hint_range(0.0, 2.0) = 0.0;
// The speckle of the kit read as a number: long and narrow it is yarns, as it is it is paper or
// skin. Thicknesses are what one sees against the light, much more than differences of paint.
uniform sampler2D mineral_grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float cloud_depth : hint_range(0.0, 2.0) = 0.0;
uniform float yarn_depth : hint_range(0.0, 2.0) = 0.4;
// Folded cloth of the edge: width (m, at most 0.05) and layers it adds.
uniform float hem_width : hint_range(0.0, 0.05) = 0.026;
uniform float hem_layers : hint_range(0.0, 4.0) = 2.0;
// Metres towards the sun past which something else casts the shadow.
uniform float own_reach : hint_range(0.0, 0.5) = 0.06;
// Bamboo rings of a lantern: one every so many metres of UV2.y from the first, radius (m).
uniform float rib_every = 0.0;
uniform float rib_first = 0.0;
uniform float rib_radius = 0.003;
uniform float rib_stops : hint_range(0.0, 1.0) = 0.85;
// Paper sinks between two rings (m).
uniform float rib_sink = 0.0;

const vec3 SNOW = vec3(0.64, 0.72, 0.84);
// Mean of the speckle, and what brings its spread to one sixth.
const float GRAIN_MEAN = 0.927;
const float GRAIN_GAIN = 3.7;

varying float other_layers;
varying float hem_distance;
varying vec3 axis_seen;
varying vec3 ground_at;
varying float facing_up;
varying flat float foot_y;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 part = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(
		mix(hash(cell), hash(cell + vec2(1.0, 0.0)), part.x),
		mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), part.x),
		part.y
	);
}

// The rain streaks and the stains that kit_surface lays on cloth and plaster.
vec3 grimed(vec3 paint) {
	float along = ground_at.x + ground_at.z;
	float height = ground_at.y - foot_y;
	float quarry = noise(vec2(along * 1.3, height * 2.7));
	float patch = noise(vec2(along * 0.35, height * 0.55) + 17.0);
	paint *= mix(vec3(1.0), mix(vec3(0.74, 0.76, 0.86), vec3(1.14, 1.05, 0.92), quarry), grime);
	float streak = noise(vec2(along * 7.0, height * 0.45)) * noise(vec2(along * 2.1, height * 0.2) + 5.0);
	streak = smoothstep(0.22, 0.55, streak);
	float splash = 1.0 - smoothstep(0.1, 1.3, height + (patch - 0.5) * 1.1);
	return mix(paint, paint * vec3(0.46, 0.46, 0.50), max(streak * 0.8, splash) * grime);
}

// The snow and the rime of kit_surface: colour and, in w, how much of the sheet they cover.
vec4 frosted(vec3 paint) {
	vec2 face = facing_up > 0.5 ? ground_at.xz : vec2(ground_at.x + ground_at.z, ground_at.y);
	float broad = noise(face * 1.6);
	float fine = noise(face * 11.0);
	float green = clamp((paint.g - max(paint.r, paint.b)) * 9.0, 0.0, 1.0);
	float grey = dot(paint, vec3(0.3, 0.6, 0.1));
	paint = mix(paint, vec3(grey) * vec3(1.20, 1.08, 0.88), green * frost);
	float lie = smoothstep(0.35, 0.85, facing_up + (broad - 0.5) * 0.7 + (fine - 0.5) * 0.3);
	float climb = 1.0 - smoothstep(0.0, 0.9, ground_at.y - foot_y + (broad - 0.5) * 0.9);
	float rime = smoothstep(0.70, 0.95, fine * 0.55 + broad * 0.5);
	float snow = clamp(max(lie, max(climb * 0.85, rime * 0.55)) * frost, 0.0, 1.0);
	return vec4(mix(paint, SNOW * (0.9 + fine * 0.2), snow), snow);
}

void vertex() {
	vec2 baked = sheet_decode(COLOR.a);
	hem_distance = baked.x;
	other_layers = baked.y;
	foot_y = MODEL_MATRIX[3].y;
	sheet_lamp_at = sheet_lamp_to_view(INSTANCE_CUSTOM.x, VIEW_MATRIX, MODEL_MATRIX);
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	ground_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing_up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
	axis_seen = normalize(mat3(VIEW_MATRIX) * MODEL_MATRIX[1].xyz);
}

void fragment() {
	// At the rim of a triangle the colour is extrapolated and may go under zero.
	vec3 seen = texture(albedo_atlas, UV).rgb * max(COLOR.rgb, vec3(0.005));
	seen *= paint_gain * tint * paint_share;
	float uneven = 0.0;
	if (cloud_depth > 0.0) {
		uneven += (texture(mineral_grain, UV2 * 2.6).r - GRAIN_MEAN) * GRAIN_GAIN * cloud_depth;
	}
	if (yarn_depth > 0.0) {
		float warp = texture(mineral_grain, UV2 * vec2(9.0, 0.7)).r;
		float weft = texture(mineral_grain, UV2.yx * vec2(9.0, 0.7) + 0.37).r;
		uneven += (warp + weft - 2.0 * GRAIN_MEAN) * 0.7 * GRAIN_GAIN * yarn_depth;
	}
	if (grime > 0.0) {
		seen = grimed(seen);
	}
	float edge = max(fwidth(hem_distance), 0.004);
	float hem = 1.0 - smoothstep(hem_width - edge, hem_width + edge, hem_distance);
	float layers = (1.0 + max(other_layers, 0.0) + hem * hem_layers) * max(1.0 + uneven, 0.2);
	seen *= 1.0 + uneven * 0.10;
	float snow = 0.0;
	if (frost > 0.0) {
		vec4 covered = frosted(seen);
		seen = covered.rgb;
		snow = covered.a;
		// A finger of snow stops what two more sheets would.
		layers += snow * 2.0;
	}
	if (relief_depth > 0.0) {
		NORMAL_MAP = texture(normal_atlas, UV).rgb;
		NORMAL_MAP_DEPTH = relief_depth;
	}
	ALBEDO = seen;
	ROUGHNESS = 0.95;
	sheet_through = sheet_cross(seen, layers);
	sheet_front = sheet_kept(seen, sheet_through);
	sheet_gap = sheet_gaps(layers);
	sheet_ground = mix(ground_colour, SNOW, frost);
	sheet_rib = vec2(1.0);
	sheet_lamp = vec4(0.0);
	LIGHT_VERTEX = sheet_shadow_point(VERTEX, own_reach + 0.12 * step(0.5, other_layers), VIEW_MATRIX);
	if (sheet_lamp_at.w > 0.0) {
		sheet_lamp = sheet_lamp_light(VERTEX, LIGHT_VERTEX, sheet_lamp_at);
	}
	if (rib_every > 0.0) {
		vec3 down = normalize(NORMAL * dot(NORMAL, axis_seen) - axis_seen + vec3(1e-5));
		float off = (fract((UV2.y - rib_first) / rib_every + 0.5) - 0.5) * rib_every;
		// Between two rings the paper hangs in, as an arc: its slope falls on a line to the middle.
		float to_middle = 1.0 - 2.0 * abs(off) / rib_every;
		NORMAL = normalize(NORMAL + down * (rib_sink * 4.0 / rib_every * to_middle * sign(off)));
		if (sheet_lamp_at.w > 0.0) {
			float slope = -dot(sheet_lamp.xyz, down) / max(-dot(sheet_lamp.xyz, NORMAL), 0.2);
			float blur = max(0.0015, fwidth(UV2.y) * 0.7);
			sheet_rib = sheet_rod(off, rib_radius, slope, blur, rib_stops);
		}
	}
}
