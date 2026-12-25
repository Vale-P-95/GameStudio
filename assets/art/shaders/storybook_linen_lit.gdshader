// The washing of storybook_linen.gdshader while LightInCloth is on: same folds, wind, patterns and
// weave, but the light goes through the matter (kit_sheet_light.gdshaderinc). Keep the two in step.
// COLOR.a: hem and other layers (sheet_decode); a model without that data hangs as one layer.
shader_type spatial;
render_mode cull_disabled, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/kit_sheet_light.gdshaderinc"

// Metres of swing one metre below the line at wind strength 1.
uniform float amplitude : hint_range(0.0, 0.5) = 0.11;
// How much lighter the threads of the pattern are than the cloth.
uniform float pattern_strength : hint_range(0.0, 1.0) = 0.42;
uniform float weave_depth : hint_range(0.0, 1.0) = 0.35;
uniform sampler2D mineral_grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float yarn_depth : hint_range(0.0, 2.0) = 0.4;
// Width of the sewn hem (m) and how many layers of cloth it adds.
uniform float hem_width : hint_range(0.0, 0.05) = 0.026;
uniform float hem_layers : hint_range(0.0, 4.0) = 2.0;
uniform float own_reach : hint_range(0.0, 0.5) = 0.04;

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
	vec2 baked = sheet_decode(COLOR.a);
	hem_distance = baked.x;
	other_layers = baked.y;
	sheet_lamp_at = vec4(0.0);
	cloth_pattern = floor(UV.x * 4.0);
	float across = (fract(UV.x * 4.0) - 0.5) * 2.4;
	float below = UV.y * 2.0;
	cloth_at = vec2(across, below);
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 out_dir = normalize(MODEL_MATRIX[2].xyz);
	float side = dot(out_dir.xz, wind_field.xy) < 0.0 ? -1.0 : 1.0;
	float here = swing(world, below, TIME) * side;
	// The slope of the wave turns the normal, so light runs over the moving cloth.
	vec3 right = normalize(MODEL_MATRIX[0].xyz);
	float slope_x = (swing(world + right * 0.05, below, TIME) * side - here) / 0.05;
	float slope_y = (swing(world, below + 0.05, TIME) * side - here) / 0.05;
	float facing = NORMAL.z < 0.0 ? -1.0 : 1.0;
	NORMAL = normalize(NORMAL + vec3(-slope_x, slope_y, 0.0) * facing);
	VERTEX.z += here;
	VERTEX.y += here * here * 0.45;
}

// 1 inside a thread band of width `band` repeated every `every` metres, softened by distance.
float stripe(float at, float every, float band) {
	float blur = fwidth(at) + 0.0012;
	float d = abs(fract(at / every) - 0.5) * every;
	float line = 1.0 - smoothstep(band * 0.5 - blur, band * 0.5 + blur, d);
	return mix(line, band / every, clamp(blur / every * 2.0, 0.0, 1.0));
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
	// Pale cloth takes darker threads, dyed cloth takes undyed ones.
	vec3 thread = light > 0.55 ? cloth * vec3(0.52, 0.58, 0.72) : mix(cloth, vec3(0.93, 0.88, 0.76), 0.75);
	cloth = mix(cloth, thread, threads * pattern_strength * 1.6);
	// Linen weave: visible within a few metres, then it melts into the colour.
	vec2 grid = cloth_at * 1900.0;
	float near = 1.0 - smoothstep(0.6, 2.2, max(fwidth(grid.x), fwidth(grid.y)));
	float weave = sin(grid.x) * sin(grid.y) * near;
	float slub = sin(cloth_at.y * 190.0 + sin(cloth_at.x * 9.0) * 3.0) * sin(cloth_at.x * 23.0 + 1.3);
	cloth *= 1.0 + weave * 0.10 * weave_depth * 2.0 + slub * 0.025;
	// Thick threads and thin ones: against the light it is the thickness that one sees.
	float yarn = texture(mineral_grain, cloth_at * vec2(9.0, 0.7)).r;
	yarn = (yarn + texture(mineral_grain, cloth_at.yx * vec2(9.0, 0.7) + 0.37).r - 1.854) * 2.6;
	// The hem is folded cloth: more layers up to the seam, then one again.
	float edge = max(fwidth(hem_distance), 0.004);
	float hem = 1.0 - smoothstep(hem_width - edge, hem_width + edge, hem_distance);
	float layers = 1.0 + max(other_layers, 0.0) + hem * hem_layers;
	ALBEDO = cloth;
	ROUGHNESS = 0.96;
	layers *= max(1.0 + yarn * yarn_depth + weave * 0.18 * weave_depth, 0.2);
	sheet_through = sheet_cross(cloth, layers);
	sheet_front = sheet_kept(cloth, sheet_through);
	sheet_gap = sheet_gaps(layers);
	sheet_ground = ground_colour;
	sheet_rib = vec2(1.0);
	sheet_lamp = vec4(0.0);
	// Lit from behind it looks past its own layers, which count as thickness; by the lit side the
	// deep folds still shade each other.
	float behind = smoothstep(0.0, 0.12, -dot(NORMAL, mat3(VIEW_MATRIX) * sun_glint.xyz));
	float reach = own_reach + 0.14 * step(0.5, other_layers);
	LIGHT_VERTEX = sheet_shadow_point(VERTEX, reach * behind, VIEW_MATRIX);
}
