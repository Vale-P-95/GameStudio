// Washing of the Blender kit (surface M_HP_HouseCloth, tools/blender/village_kit/linen.py). The
// folds are in the mesh; here are the weave, the woven pattern, the sun through the cloth and
// the wind. Both layers of a garment move together, along the local Z of the line.
// UV.x = (pattern + metres across / 2.4 + 0.5) / 4, with pattern 0 plain, 1 stripes, 2 checks,
// 3 bands. V holds the metres below the line / 2, stored upside down by the glTF exporter.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"
#ifdef PLANT_LEVELS
#include "res://assets/art/shaders/gradual.gdshaderinc"
#endif

// How much lighter the threads of the pattern are than the cloth.
uniform float pattern_strength : hint_range(0.0, 1.0) = 0.42;
uniform float weave_depth : hint_range(0.0, 1.0) = 0.35;
uniform float light_through : hint_range(0.0, 1.0) = 0.55;

varying vec2 cloth_at;
varying flat float cloth_pattern;

#ifdef KIT_SWAY
// Pieces with embroidery or patches laid on the cloth move by position instead of by UV: the
// threads on top have one UV for all their length and would sink into the cloth.
#include "res://assets/art/shaders/kit_sway.gdshaderinc"
#else
// The motion of a real cloth, simulated once in Blender (tools/blender/cloth/): offset of
// each point from the still cloth over across, below and time, in a light and in a strong wind.
uniform sampler3D breeze_field : filter_linear, repeat_enable;
uniform sampler3D gust_field : filter_linear, repeat_enable;
uniform vec3 field_cells = vec3(24.0, 24.0, 96.0);
uniform vec2 field_metres = vec2(1.2, 1.15);
uniform float period = 8.0;

vec3 pull(vec2 at, float turn, float force) {
	vec2 cell = (clamp(vec2(at.x / field_metres.x + 0.5, at.y / field_metres.y), 0.0, 1.0) * (field_cells.xy - 1.0) + 0.5) / field_cells.xy;
	vec3 soft = texture(breeze_field, vec3(cell, turn)).xyz;
	vec3 hard = texture(gust_field, vec3(cell, turn)).xyz;
	return force < 0.5 ? soft * force * 2.0 : mix(soft, hard, force * 2.0 - 1.0);
}
#endif

void vertex() {
#ifdef PLANT_LEVELS
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
#endif
	cloth_pattern = floor(UV.x * 4.0);
	float across = (fract(UV.x * 4.0) - 0.5) * 2.4;
	float below = (1.0 - UV.y) * 2.0;  // the exporter turns V upside down
	cloth_at = vec2(across, below);
#ifdef KIT_SWAY
	kit_sway(VERTEX, NORMAL, MODEL_MATRIX, TIME);
#else
	// Every garment of a line, and every line, is somewhere else in the same gust.
	vec3 hung = (MODEL_MATRIX * vec4(VERTEX.x - across, 0.0, 0.0, 1.0)).xyz;
	float own = dot(hung.xz, vec2(0.29, 0.23));
	float turn = TIME / period + own;
	vec2 out_dir = normalize(MODEL_MATRIX[2].xz);
	float facing_wind = dot(out_dir, wind_field.xy);
	float gust = wind_field.w * (0.5 + 0.5 * sin(dot(hung.xz, wind_field.xy) * 0.35 - TIME * 1.3 + own * 9.0));
	float force = clamp((0.42 * wind_field.z + 0.9 * gust) * mix(0.5, 1.0, abs(facing_wind)), 0.0, 1.0);
	vec3 side = vec3(1.0, 1.0, facing_wind < 0.0 ? 1.0 : -1.0);
	vec3 here = pull(cloth_at, turn, force) * side;
	if (!IN_SHADOW_PASS) {
		// The slope of the moving cloth turns the normal, so light runs over it.
		const float STEP = 0.05;
		float slope_x = (pull(cloth_at + vec2(STEP, 0.0), turn, force).z * side.z - here.z) / STEP;
		float slope_y = (pull(cloth_at + vec2(0.0, STEP), turn, force).z * side.z - here.z) / STEP;
		float face = NORMAL.z < 0.0 ? -1.0 : 1.0;
		NORMAL = normalize(NORMAL + vec3(-slope_x, slope_y, 0.0) * face);
	}
	// The hem on the line stays between its pegs.
	float held = smoothstep(0.02, 0.25, below);
	VERTEX += here * held;
#endif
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
