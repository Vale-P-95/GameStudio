// Living fire with a body: the ray that enters the box of the flame walks through it and gathers
// tongues that rise, bend with the draught, split and burn out (src/vfx/hearth_fire.gd). It keeps
// its volume from the side, from above and when the camera walks round it, in one draw call.
// Premultiplied alpha: the body of the flame covers what is behind it, the glow only adds light.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_back, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
// Four independent smooth fields, seamless (tools/vfx/make_fire_noise.py).
uniform sampler3D fire_noise : filter_linear, repeat_enable, hint_default_white;
uniform vec3 core_color : source_color = vec3(1.0, 0.84, 0.36);
uniform vec3 body_color : source_color = vec3(1.0, 0.42, 0.05);
uniform vec3 edge_color : source_color = vec3(0.86, 0.17, 0.015);
uniform float energy : hint_range(0.0, 8.0) = 2.0;
uniform float speed : hint_range(0.1, 4.0) = 1.0;
// 0 = smooth gradient, 1 = painted bands.
uniform float painted : hint_range(0.0, 1.0) = 0.45;
instance uniform float seed = 0.0;
// Strength of the fire, written every frame by the script.
instance uniform float level = 1.0;
// Width, height and depth of the flames (m); the box is wider, to leave room for the draught.
instance uniform vec3 extent = vec3(0.8, 0.6, 0.4);

const int STEPS = 18;
// How much wider than the flames the box is (ROOM of the script).
const vec3 ROOM = vec3(1.5, 1.45, 1.5);

varying vec3 from_eye;
varying flat vec3 eye;

void vertex() {
	eye = (inverse(MODEL_MATRIX) * vec4(INV_VIEW_MATRIX[3].xyz, 1.0)).xyz;
	from_eye = VERTEX - eye;
}

// Heat of the fire at a point: x and z in -1..1 across the bed, y in 0..1 up to the tallest tip.
// 0 or less outside, 1 in the heart.
float heat_at(vec3 p, float t) {
	float y = max(p.y, 0.0);
	float off = seed * 0.37;
	// The size of the licks follows the metres, so a small fire has few tongues and a wide one many.
	vec3 m = p * vec3(extent.x * 0.5, extent.y, extent.z * 0.5) / clamp(extent.x, 0.22, 0.9);
	vec4 slow = textureLod(fire_noise, vec3(m.x * 0.34, m.y * 0.30 - t * 0.42, m.z * 0.34) + off, 0.0);
	vec4 quick = textureLod(fire_noise, vec3(m.x * 0.62, m.y * 0.46 - t * 0.86, m.z * 0.62) - off, 0.0);
	// The draught carries the tips away, the foot stays on the logs.
	vec2 lean = (slow.xy - 0.5) * 1.5 * y + (quick.zw - 0.5) * 0.9 * y * (1.0 - 0.3 * y);
	vec2 at = p.xz + lean;
	// Narrow where it leaves the wood, full a hand above it.
	at *= mix(1.45, 1.0, smoothstep(0.0, 0.22, y));
	float around = dot(at, at);
	// Every spot of the bed throws its own tongue, that climbs and falls back.
	vec2 bed = at * extent.xz * 0.5 / clamp(extent.x, 0.22, 0.9);
	float rise = textureLod(fire_noise, vec3(bed.x * 0.80, t * 0.23 + off, bed.y * 0.80), 0.0).z;
	float top = min(mix(0.10, 1.12, smoothstep(0.22, 0.80, rise)) * (1.06 - 0.60 * around) * level, 1.36);
	float v = y / max(top, 0.06);
	float body = 1.0 - around * (0.95 + 1.5 * v);
	body = min(body, (1.0 - v) * 1.35);
	// Bites that eat the flame from the sides, stronger towards the tip.
	body -= (0.62 - quick.x) * smoothstep(0.05, 0.85, v) * 1.35;
	// Nothing reaches the walls of the box, or the flame would look cut with a knife.
	vec3 edge = smoothstep(vec3(1.12, 1.20, 1.12), ROOM * vec3(0.99), abs(p));
	return body - max(edge.x, max(edge.y, edge.z)) * 1.2;
}

void fragment() {
	vec3 dir = from_eye;
	// The mesh is a box of one metre standing on its foot, stretched by the node.
	const vec3 half_box = vec3(0.5);
	const vec3 middle = vec3(0.0, 0.5, 0.0);
	vec3 inv_dir = 1.0 / (dir + vec3(1e-6));
	vec3 a = (middle - half_box - eye) * inv_dir;
	vec3 b = (middle + half_box - eye) * inv_dir;
	vec3 low = min(a, b);
	vec3 high = max(a, b);
	float near = max(max(low.x, low.y), max(low.z, 0.0));
	float far = min(high.x, min(high.y, high.z));
	// The logs, the pot and the mouth of the oven stop the ray.
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float wall = (behind.z / behind.w) / VERTEX.z;
	float stop = min(far, wall);
	float walk = (stop - near) / float(STEPS);
	float metres = walk * length(VERTEX);
	float t = TIME * speed;
	// Half a step of dither hides the layers without showing any grain.
	float dither = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	vec3 light = vec3(0.0);
	float cover = 0.0;
	if (metres > 0.0) {
		// The same fire looks as solid in an oven as in a bonfire.
		float thick = 15.0 / min(extent.x, extent.z);
		for (int i = 0; i < STEPS; i++) {
			vec3 p = (eye + dir * (near + (float(i) + 0.35 + 0.3 * dither) * walk)) * ROOM * vec3(2.0, 1.0, 2.0);
			float heat = heat_at(p, t);
			if (heat <= 0.0) {
				continue;
			}
			float ramp = clamp(heat * 1.55 * (1.0 - 0.45 * p.y), 0.0, 1.0);
			ramp = mix(ramp, (floor(ramp * 4.0) + smoothstep(0.25, 0.75, fract(ramp * 4.0))) / 4.0, painted);
			vec3 col = mix(edge_color, body_color, smoothstep(0.04, 0.40, ramp));
			col = mix(col, core_color, smoothstep(0.42, 0.92, ramp));
			float drop = 1.0 - exp(-smoothstep(0.0, 0.16, heat) * mix(0.55, 1.0, ramp) * thick * metres);
			light += (1.0 - cover) * drop * col * mix(0.60, 1.15, ramp);
			cover += (1.0 - cover) * drop;
			if (cover > 0.97) {
				break;
			}
		}
	}
	ALBEDO = light * energy * mix(0.8, 1.1, level);
	ALPHA = cover * 0.88;
}
