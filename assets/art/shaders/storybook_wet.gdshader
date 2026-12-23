// Rain-wet land: one full screen pass that darkens what is drawn and lays a sheen of sky on
// flat ground, with puddles and drop rings. Normals come from the depth, so it works on
// terrain, roads and roofs without touching their shaders.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler2D puddle_noise : filter_linear_mipmap, repeat_enable;
uniform vec4 sheen_color : source_color = vec4(0.36, 0.43, 0.54, 1.0);
uniform vec4 soak_color : source_color = vec4(0.04, 0.05, 0.08, 1.0);
uniform float wetness : hint_range(0.0, 1.0) = 1.0;
uniform float fade_end = 90.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// One ring per cell of the ground, growing and fading with its own phase.
float ring(vec2 p, float t) {
	vec2 id = floor(p);
	float age = fract(t * 1.3 + hash(id));
	vec2 centre = vec2(hash(id + 3.1), hash(id + 7.7)) * 0.5 + 0.25;
	float d = length(fract(p) - centre);
	return smoothstep(0.04, 0.0, abs(d - age * 0.25)) * (1.0 - age);
}

// The drop that has just hit: a short bright crown, in a new place every time.
float splash(vec2 p, float t) {
	vec2 id = floor(p);
	float beat = t * 2.4 + hash(id);
	float age = fract(beat) * 4.0;
	if (age >= 1.0) {
		return 0.0;
	}
	vec2 centre = vec2(hash(id + floor(beat)), hash(id.yx + floor(beat) * 1.7)) * 0.6 + 0.2;
	float d = length(fract(p) - centre);
	float crown = smoothstep(0.09, 0.02, abs(d - 0.05 - age * 0.18)) * (1.0 - age);
	// The bead thrown up where the drop lands.
	return max(crown, smoothstep(0.11, 0.03, d) * step(age, 0.3));
}

void fragment() {
	float depth = texture(depth_texture, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(SCREEN_UV, depth) * 2.0 - 1.0;
	bool is_sky = depth >= 0.999999;
#else
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, depth);
	bool is_sky = depth <= 0.000001;
#endif
	vec4 view = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	view.xyz /= view.w;
	vec3 world = (INV_VIEW_MATRIX * vec4(view.xyz, 1.0)).xyz;
	vec3 normal = normalize(cross(dFdx(world), dFdy(world)));
	float flat_ground = smoothstep(0.85, 0.98, abs(normal.y));
	float puddle = smoothstep(0.4, 0.75, texture(puddle_noise, world.xz * 0.03).r) * flat_ground;
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - world);
	float grazing = pow(1.0 - clamp(to_eye.y, 0.0, 1.0), 4.0);
	float near = 1.0 - smoothstep(fade_end * 0.5, fade_end, length(view.xyz));
	float sheen = flat_ground * (grazing * 0.2 + puddle * (0.06 + grazing * 0.3));
	sheen += ring(world.xz * 3.0, TIME) * puddle * near * 0.5;
	// Splashes show only close by: farther they would be noise.
	float close = 1.0 - smoothstep(9.0, 22.0, length(view.xyz));
	float crowns = 0.0;
	if (close > 0.0) {
		float drop = splash(world.xz * 2.6, TIME) + splash(world.xz * 3.7 + 11.0, TIME * 1.13);
		crowns = min(drop, 1.0) * flat_ground * close;
		sheen += crowns * 2.0;
	}
	float soak = 0.28;
	float total = soak + sheen;
	ALBEDO = mix(soak_color.rgb, sheen_color.rgb, sheen / max(total, 0.001));
	// A splash is as bright in a drizzle as in a downpour: the drizzle only has fewer wet sheens.
	float shown = clamp(total, 0.0, 0.85) * wetness + crowns * min(wetness * 3.0, 1.0) * 0.6;
	ALPHA = is_sky ? 0.0 : min(shown, 0.85);
}
