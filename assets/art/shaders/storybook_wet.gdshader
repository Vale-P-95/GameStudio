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

// The beads a drop throws up: four of them, out and down on small arcs, above the ground at `p`
// (metres). `height` is how far over that ground the pixel stands.
float beads(vec2 p, float height, float t) {
	const float CELL = 0.385;
	vec2 id = floor(p / CELL);
	float beat = t * 2.4 + hash(id);
	float age = fract(beat) * 3.0;
	if (age >= 1.0) {
		return 0.0;
	}
	vec2 centre = (id + vec2(hash(id + floor(beat)), hash(id.yx + floor(beat) * 1.7)) * 0.5
			+ 0.25) * CELL;
	float up = (0.03 + 0.09 * hash(id + 5.2)) * 4.0 * age * (1.0 - age);
	if (abs(height - up) > 0.02) {
		return 0.0;
	}
	float turn = hash(id + 9.1) * 6.2831853;
	vec2 out_a = vec2(cos(turn), sin(turn)) * 0.09 * age;
	vec2 out_b = vec2(-out_a.y, out_a.x);
	vec2 d = p - centre;
	float near_bead = min(min(length(d - out_a), length(d + out_a)),
			min(length(d - out_b), length(d + out_b)));
	return smoothstep(0.014, 0.005, near_bead) * (1.0 - age * 0.5);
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
	// The beads stand above the ground: each pixel asks the ground drawn a little lower on the
	// screen whether a drop has just hit there. Only within a few steps of the camera.
	float spray = 0.0;
	float reach = 1.0 - smoothstep(5.0, 9.0, -view.z);
	if (reach > 0.0 && !is_sky) {
		float per_metre = PROJECTION_MATRIX[1][1] * 0.5 / max(-view.z, 0.3);
		for (int i = 1; i <= 4; i++) {
			float height = 0.028 * float(i);
			vec2 foot_uv = SCREEN_UV + vec2(0.0, height * abs(per_metre));
			float foot_depth = texture(depth_texture, foot_uv).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
			vec4 foot = INV_PROJECTION_MATRIX * vec4(vec3(foot_uv, foot_depth) * 2.0 - 1.0, 1.0);
#else
			vec4 foot = INV_PROJECTION_MATRIX * vec4(foot_uv * 2.0 - 1.0, foot_depth, 1.0);
#endif
			vec3 ground = (INV_VIEW_MATRIX * vec4(foot.xyz / foot.w, 1.0)).xyz;
			spray = max(spray, beads(ground.xz, height, TIME));
		}
		spray *= reach;
	}
	float soak = 0.28;
	float total = soak + sheen;
	ALBEDO = mix(soak_color.rgb, sheen_color.rgb, sheen / max(total, 0.001));
	ALBEDO = mix(ALBEDO, sheen_color.rgb * 1.6, spray);
	// A splash is as bright in a drizzle as in a downpour: the drizzle only has fewer wet sheens.
	float shown = clamp(total, 0.0, 0.85) * wetness + crowns * min(wetness * 3.0, 1.0) * 0.35
			+ spray * min(wetness * 3.0, 1.0) * 0.8;
	ALPHA = is_sky ? 0.0 : min(shown, 0.85);
}
