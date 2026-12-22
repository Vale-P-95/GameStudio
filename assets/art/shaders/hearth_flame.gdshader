// Painted fire for hearths, forges, ovens and campfires (src/vfx/hearth_fire.gd stacks three cards).
// Tongues rise from a moving height profile, bend with the draught and break into licks at the tips.
// Premultiplied alpha: the body of the flame covers what is behind it, the glow only adds light.
shader_type spatial;
render_mode skip_vertex_transform, blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 core_color : source_color = vec3(1.0, 0.80, 0.30);
uniform vec3 body_color : source_color = vec3(1.0, 0.44, 0.05);
uniform vec3 edge_color : source_color = vec3(0.88, 0.14, 0.01);
uniform vec3 root_color : source_color = vec3(0.25, 0.32, 0.75);
uniform float energy : hint_range(0.0, 8.0) = 1.4;
// How many tongues across the card.
uniform float tongues : hint_range(0.5, 8.0) = 3.0;
uniform float speed : hint_range(0.1, 4.0) = 1.0;
// 0 = smooth gradient, 1 = three painted bands.
uniform float painted : hint_range(0.0, 1.0) = 0.35;
instance uniform float seed = 0.0;
// Strength of the fire, written every frame by the script.
instance uniform float level = 1.0;

void vertex() {
	// Turns around the vertical axis only, so the flame always stands on its logs.
	vec3 center = MODEL_MATRIX[3].xyz;
	vec3 look = INV_VIEW_MATRIX[3].xyz - center;
	look.y = 0.0;
	look = length(look) > 0.001 ? normalize(look) : vec3(0.0, 0.0, 1.0);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look));
	vec3 scale = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
	vec3 world = center + side * VERTEX.x * scale.x + vec3(0.0, 1.0, 0.0) * VERTEX.y * scale.y;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	NORMAL = (VIEW_MATRIX * vec4(look, 0.0)).xyz;
}

float cell(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Smooth value noise, 0..1: soft shapes without any grain.
float flow(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(cell(i), cell(i + vec2(1.0, 0.0)), f.x),
			mix(cell(i + vec2(0.0, 1.0)), cell(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float t = TIME * speed;
	float y = 1.0 - UV.y;
	float x = UV.x * 2.0 - 1.0;
	// The draught bends the whole fire; the curl climbs with the flame and grows towards the tips.
	float sway = (flow(vec2(t * 0.55, seed * 5.1)) - 0.5) * 0.34;
	float curl = flow(vec2(x * 1.1 + seed * 9.0, y * 2.6 - t * 2.1)) - 0.5;
	float ripple = flow(vec2(x * 2.6 - seed * 7.0, y * 5.5 - t * 3.9)) - 0.5;
	float px = x + sway * y * y + curl * 0.72 * smoothstep(0.05, 0.9, y) + ripple * 0.20 * smoothstep(0.1, 0.8, y);
	float heat = 0.0;
	float shape = 0.0;
	int count = int(clamp(tongues * 1.8, 2.0, 7.0));
	for (int i = 0; i < count; i++) {
		float own = float(i) * 3.17 + seed * 11.0;
		// Evenly spread, each drifting a little.
		float slot = (float(i) + 0.5) / float(count) * 2.0 - 1.0;
		float place = slot * 0.66 + (flow(vec2(t * 0.35, own)) - 0.5) * 0.30;
		// Each tongue climbs, stretches and falls back at its own pace; the middle ones are taller.
		float rise = mix(0.30, 1.08, flow(vec2(t * 1.15 + own, own * 1.7)));
		rise *= (1.0 - 0.50 * slot * slot) * level;
		float wide = (0.58 / float(count) + 0.07) * (0.80 + 0.45 * flow(vec2(t * 0.7, own + 4.0)));
		float v = y / max(rise, 0.05);
		float belly = pow(max(1.0 - v, 0.0), 0.72) * (0.70 + 1.10 * v);
		float inside = 1.0 - abs(px - place) / max(wide * belly, 0.001);
		inside -= max(ripple, 0.0) * 1.1 * smoothstep(0.45, 1.0, v);
		inside *= step(v, 1.0);
		shape = max(shape, inside);
		heat = max(heat, clamp(inside * 1.25, 0.0, 1.0) * (1.0 - 0.78 * pow(v, 0.9)));
	}
	// Now and then a lick tears off the top and burns out on its way up.
	for (int i = 0; i < 2; i++) {
		float clock = t * 0.62 + float(i) * 0.5 + seed * 3.0;
		float turn = floor(clock);
		float age = fract(clock);
		vec2 at = vec2((cell(vec2(turn, seed + float(i))) - 0.5) * 0.7, 0.42 + age * 0.52);
		vec2 off = (vec2(px, y) - at) / (vec2(0.085, 0.10) * (1.0 - age) * level);
		float drop = 1.0 - length(off + vec2(0.0, off.y * 0.25 * sign(off.y)));
		shape = max(shape, drop * step(0.12, age));
		heat = max(heat, clamp(drop, 0.0, 1.0) * 0.42 * step(0.12, age));
	}
	// Rounded foot, sunk among the logs.
	float foot = smoothstep(0.0, 0.10, y - 0.10 * x * x);
	float body = smoothstep(0.0, 0.16, shape) * foot * smoothstep(1.0, 0.86, abs(x)) * smoothstep(1.0, 0.9, y);
	float ramp = clamp(heat * 1.35, 0.0, 1.0);
	ramp = mix(ramp, (floor(ramp * 4.0) + smoothstep(0.30, 0.70, fract(ramp * 4.0))) / 4.0, painted);
	vec3 col = mix(edge_color, body_color, smoothstep(0.06, 0.42, ramp));
	col = mix(col, core_color, smoothstep(0.45, 0.95, ramp));
	float root = smoothstep(0.13, 0.0, y) * (1.0 - smoothstep(0.3, 0.9, ramp));
	col = mix(col, root_color, root * 0.12);
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float soft = clamp((VERTEX.z - behind.z / behind.w) / 0.06, 0.0, 1.0);
	float alpha = body * mix(0.55, 0.95, smoothstep(0.0, 0.5, ramp)) * soft;
	ALBEDO = col * energy * mix(0.55, 1.0, ramp) * alpha * mix(0.8, 1.1, level);
	ALPHA = alpha * 0.85;
}
