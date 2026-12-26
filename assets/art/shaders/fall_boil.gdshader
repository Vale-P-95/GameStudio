// Foam that boils at the foot of a waterfall and drifts away in broken rings (waterfall.gd).
// UV runs over the disc, its centre is the foot of the fall. The heaps under the fall rise and sink,
// shade themselves, and thin out into lace: a flat white disc looked like a plate on the pool.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, shadows_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 foam_color : source_color = vec3(0.95, 0.99, 0.99);
// Light that comes through the water between the heaps.
uniform vec3 trough_color : source_color = vec3(0.46, 0.64, 0.68);
uniform float metres = 9.0;
// A small spout breaks its pool into smaller heaps than a wide fall does.
uniform float finer = 1.0;
// How high the heaps stand over the pool (m).
uniform float heave = 0.16;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
// Metres over which the foam thins out against stones and banks: 0 leaves a cut edge.
uniform float soft_foot = 0.0;

// Height of the foam (0-1): two drifts half a cycle apart, each faded out before it wraps round.
float heaps(vec2 at, float lod) {
	float first = fract(TIME * 0.16);
	float second = fract(first + 0.5);
	float blend = abs(first * 2.0 - 1.0);
	// The whole pattern widens from the foot: pushed along the rays it drew a star in the middle.
	vec2 one = at * mix(1.35, 0.70, first);
	vec2 two = at * mix(1.35, 0.70, second) + vec2(3.7, 1.9);
	float big = mix(textureLod(flow_noise, one * 0.17, lod).r, textureLod(flow_noise, two * 0.17, lod).r, blend);
	float small = mix(textureLod(flow_noise, one * 0.61 + 0.3, lod).r, textureLod(flow_noise, two * 0.61 + 0.3, lod).r, blend);
	return big * 0.62 + small * 0.38;
}

void vertex() {
	vec2 at = (UV - 0.5) * metres;
	float away = length(at) / (metres * 0.5);
	VERTEX.y += (heaps(at * finer, 2.0) - 0.35) * heave * smoothstep(0.7, 0.05, away);
}

void fragment() {
	vec2 at = (UV - 0.5) * metres;
	float away = length(at) / (metres * 0.5);
	// Bubbles: a fine grain that eats into the heaps, or the foam looks like a cloud.
	float grain = texture(flow_noise, at * 1.7 + vec2(TIME * 0.05, -TIME * 0.04)).r - 0.5;
	float smooth_level = heaps(at * finer, 0.0);
	float level = smooth_level + grain * 0.28;
	// The outline is torn by a slow, wide pattern: tongues that reach out and draw back.
	// Under the fall itself there is always foam.
	float torn = away + (texture(flow_noise, at * 0.09 + TIME * 0.02).r - 0.5) * 1.1 * smoothstep(0.0, 0.5, away);
	float core = smoothstep(0.62, 0.08, torn);
	// Lace: the film breaks into threads round dark holes, more holes the farther it drifts.
	float threads = 1.0 - smoothstep(0.02, 0.10, abs(level - 0.42));
	float froth = smoothstep(0.60 - core * 0.27, 0.76 - core * 0.20, level);
	float lace = threads * smoothstep(1.0, 0.3, torn) * 0.7;
	// The foot of the fall itself is always white, and a thin film joins the heaps round it.
	float foot = smoothstep(0.42, 0.10, away + grain * 0.3) * 0.8;
	float cover = max(max(froth, lace), max(foot, core * 0.35)) * smoothstep(1.0, 0.72, away);

	// The heaps catch the light on the side turned to it.
	float reach = 0.09;
	vec2 slope = vec2(heaps((at + vec2(reach, 0.0)) * finer, 0.0) - smooth_level, heaps((at + vec2(0.0, reach)) * finer, 0.0) - smooth_level) / reach;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-slope.x * 0.8, 1.0, -slope.y * 0.8)), 0.0)).xyz);
	float raised = smoothstep(0.32, 0.68, level);
	ALBEDO = mix(trough_color, foam_color, clamp(raised * 0.75 + 0.25 * core, 0.0, 1.0)) * 0.86;
	ROUGHNESS = 1.0;
	ALPHA = clamp(cover, 0.0, 0.96);
	if (soft_foot > 0.0) {
		vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
		ALPHA *= smoothstep(0.0, soft_foot, VERTEX.z - behind.z / behind.w);
	}
}
