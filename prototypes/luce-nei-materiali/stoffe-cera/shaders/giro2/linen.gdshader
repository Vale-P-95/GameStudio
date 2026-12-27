// PROTOTYPE - NOT FOR PRODUCTION
// Round two of the washing: same folds, wind, patterns and weave as storybook_linen.gdshader, the
// light goes through the matter (sheet.gdshaderinc).
// COLOR.a (written by tools/bake_layers.py, no extra bytes) holds two small numbers:
// low half = other layers of the garment behind this one, high half = distance from the hem (4 mm).
shader_type spatial;
render_mode cull_disabled, specular_disabled;

#include "res://shaders/before/wind.gdshaderinc"
#include "res://shaders/giro2/sheet.gdshaderinc"

uniform float amplitude : hint_range(0.0, 0.5) = 0.11;
uniform float pattern_strength : hint_range(0.0, 1.0) = 0.42;
uniform float weave_depth : hint_range(0.0, 1.0) = 0.35;
// Width of the sewn hem (m) and how many layers of cloth it adds.
uniform float hem_width = 0.026;
uniform float hem_layers = 2.0;
uniform float yarn_depth : hint_range(0.0, 2.0) = 0.4;
// The whites of the game are brighter than cloth that also lets light through can be.
uniform float cloth_tone = 1.0;
uniform sampler2D thickness_map : filter_linear_mipmap_anisotropic, repeat_enable;

varying vec2 cloth_at;
varying flat float cloth_pattern;
varying float other_layers;
varying float hem_distance;

float swing(vec3 world, float below, float time) {
	float drop = smoothstep(0.02, 1.0, below);
	float gust = wind_field.w * (0.5 + 0.5 * sin(dot(world.xz, wind_field.xy) * 0.11 - time * 1.3));
	float phase = dot(world.xz, vec2(1.3, 1.7)) + below * 2.6 - time * (2.1 + wind_field.w);
	float wave = sin(phase) * 0.55 + sin(phase * 2.3 + 1.7) * 0.22 + sin(phase * 4.1) * 0.07 * drop;
	return amplitude * wind_field.z * (0.35 + gust * 1.2 + wave * (0.7 + gust)) * drop;
}

void vertex() {
	lamp_seen = vec4(0.0);
	cloth_pattern = floor(UV.x * 4.0);
	float across = (fract(UV.x * 4.0) - 0.5) * 2.4;
	float below = UV.y * 2.0;
	cloth_at = vec2(across, below);
	// Decoded on the vertex, where the byte is exact; what is interpolated is already in units.
	float code = floor(COLOR.a * 255.0 + 0.5);
	hem_distance = floor(code / 16.0) * 0.004;
	other_layers = mod(code, 16.0) * 0.25;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 out_dir = normalize(MODEL_MATRIX[2].xyz);
	float side = dot(out_dir.xz, wind_field.xy) < 0.0 ? -1.0 : 1.0;
	float here = swing(world, below, TIME) * side;
	vec3 right = normalize(MODEL_MATRIX[0].xyz);
	float slope_x = (swing(world + right * 0.05, below, TIME) * side - here) / 0.05;
	float slope_y = (swing(world, below + 0.05, TIME) * side - here) / 0.05;
	float turned = NORMAL.z < 0.0 ? -1.0 : 1.0;
	NORMAL = normalize(NORMAL + vec3(-slope_x, slope_y, 0.0) * turned);
	VERTEX.z += here;
	VERTEX.y += here * here * 0.45;
}

float stripe(float at, float every, float band) {
	float blur = fwidth(at) + 0.0012;
	float d = abs(fract(at / every) - 0.5) * every;
	float line = 1.0 - smoothstep(band * 0.5 - blur, band * 0.5 + blur, d);
	return mix(line, band / every, clamp(blur / every * 2.0, 0.0, 1.0));
}

// One when the wave `phase` is many pixels wide, zero before it can shimmer.
float resolved(float phase) {
	return 1.0 - smoothstep(0.6, 2.2, fwidth(phase));
}

void fragment() {
	float threads = 0.0;
	if (cloth_pattern > 2.5) {
		threads = max(stripe(cloth_at.y, 0.34, 0.075), stripe(cloth_at.y + 0.075, 0.34, 0.012));
	} else if (cloth_pattern > 1.5) {
		threads = 0.5 * stripe(cloth_at.x, 0.12, 0.05) + 0.5 * stripe(cloth_at.y, 0.12, 0.05);
	} else if (cloth_pattern > 0.5) {
		threads = max(stripe(cloth_at.x, 0.11, 0.026), stripe(cloth_at.x + 0.03, 0.11, 0.007));
	}
	// At the rim of a triangle the colour is extrapolated and may go under zero.
	vec3 cloth = max(COLOR.rgb, vec3(0.005)) * 0.9;
	float light = dot(cloth, vec3(0.3, 0.6, 0.1));
	vec3 thread = light > 0.55 ? cloth * vec3(0.52, 0.58, 0.72) : mix(cloth, vec3(0.93, 0.88, 0.76), 0.75);
	cloth = mix(cloth, thread, threads * pattern_strength * 1.6);
	vec2 grid = cloth_at * 1900.0;
	float weave = sin(grid.x) * sin(grid.y) * min(resolved(grid.x), resolved(grid.y));
	float slub_at = cloth_at.y * 190.0 + sin(cloth_at.x * 9.0) * 3.0;
	float slub = sin(slub_at) * sin(cloth_at.x * 23.0 + 1.3) * resolved(slub_at);
	// The hem is folded cloth: more layers up to the seam, then one again.
	float edge = max(fwidth(hem_distance), 0.0008);
	float hem = 1.0 - smoothstep(hem_width - edge, hem_width + edge, hem_distance);
	float layers = 1.0 + max(other_layers, 0.0) + hem * hem_layers;
	// Thick threads and thin ones, warp and weft: seen against the light it is the thickness that
	// varies, not the paint.
	float yarn = (texture(thickness_map, cloth_at * 2.6).g - 0.5) * yarn_depth;
	ALBEDO = cloth * (1.0 + weave * 0.10 * weave_depth * 2.0 + slub * 0.025);
	ROUGHNESS = 0.96;
	float thick = layers * (1.0 + yarn + weave * 0.18 * weave_depth);
	sheet_through = sheet_cross(cloth * cloth_tone, layer_thickness, thick, loose_light);
	sheet_front = sheet_kept(cloth * cloth_tone, sheet_through, front_gain);
	sheet_gap = pow(gap_share, thick);
	sheet_rib = vec2(1.0);
	sheet_lamp = vec4(0.0);
	// A garment of two layers looks past both; a single sheet only past itself, so that its deep
	// folds still shade it.
	float reach = other_layers > 0.5 ? 0.18 : 0.04;
	LIGHT_VERTEX = sheet_shadow_point(VERTEX, NORMAL, reach, VIEW_MATRIX, lamp_seen);
}
