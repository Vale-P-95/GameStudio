// Washing of the Blender kit (surface M_HP_HouseCloth, tools/blender/village_kit/linen.py). The
// folds are in the mesh; here are the weave, the woven pattern, the sun through the cloth and
// the wind. Both layers of a garment move together, along the local Z of the line.
// UV.x = (pattern + metres across / 2.4 + 0.5) / 4, with pattern 0 plain, 1 stripes, 2 checks,
// 3 bands. UV.y = metres below the line / 2, so the wind grows from the pegs down.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"

// Metres of swing one metre below the line at wind strength 1.
uniform float amplitude : hint_range(0.0, 0.5) = 0.11;
// How much lighter the threads of the pattern are than the cloth.
uniform float pattern_strength : hint_range(0.0, 1.0) = 0.42;
uniform float weave_depth : hint_range(0.0, 1.0) = 0.35;
uniform float light_through : hint_range(0.0, 1.0) = 0.55;

varying vec2 cloth_at;
varying flat float cloth_pattern;

float swing(vec3 world, float below, float time) {
	float drop = smoothstep(0.02, 1.0, below);
	float gust = wind_field.w * (0.5 + 0.5 * sin(dot(world.xz, wind_field.xy) * 0.11 - time * 1.3));
	float phase = dot(world.xz, vec2(1.3, 1.7)) + below * 2.6 - time * (2.1 + wind_field.w);
	float wave = sin(phase) * 0.55 + sin(phase * 2.3 + 1.7) * 0.22 + sin(phase * 4.1) * 0.07 * drop;
	return amplitude * wind_field.z * (0.35 + gust * 1.2 + wave * (0.7 + gust)) * drop;
}

void vertex() {
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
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
	vec3 cloth = COLOR.rgb * 0.9;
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
	ALBEDO = cloth;
	ROUGHNESS = 0.96;
	BACKLIGHT = cloth * light_through * 0.6;
}
