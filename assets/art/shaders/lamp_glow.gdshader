// What a lit lamp shows (src/vfx/lamp_glow.gd): a painted flame behind the pane, a shaped halo
// in the air around the lantern and, at night, a few moths. One instance per lamp, all in one draw.
// COLOR: rgb = colour of the light, a = 1 when a flame is painted.
// INSTANCE_CUSTOM: half width and half height of the glass (m), seed, halo radius (m, negative
// when moths come to this lamp). Vertex UV2.x: 0 halo, 1 flame, 2 and up moths.
// Godot 4.7 Forward+. Budget: one draw per owner, five quads per lamp (all but the halo collapse
// past a few tens of metres), one depth read on the halo only, no textures.
// Premultiplied alpha: the flame and the moths cover what is behind them, the halo only adds light.
shader_type spatial;
render_mode skip_vertex_transform, blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
// Seconds of the owner of the lamps, so that glass and light waver together.
uniform float clock = 0.0;
// 0 = high sun, 1 = night.
uniform float night : hint_range(0.0, 1.0) = 1.0;
uniform float halo_energy : hint_range(0.0, 4.0) = 0.75;
uniform float flame_energy : hint_range(0.0, 6.0) = 2.2;
// Distances (m) over which the flame, the halo and the moths leave the picture.
uniform vec2 flame_fade = vec2(32.0, 42.0);
uniform vec2 halo_fade = vec2(70.0, 100.0);
uniform vec2 moth_fade = vec2(14.0, 20.0);

varying flat vec4 tint;
varying flat float part;
varying flat float seed;
varying flat float flicker;
varying flat float seen;
varying vec2 at;

float hash01(int i, int salt) {
	uint h = uint(i) * 374761393u + uint(salt) * 668265263u;
	h = (h ^ (h >> 13u)) * 1274126177u;
	h = h ^ (h >> 16u);
	return float(h & 0xFFFFu) / 65535.0;
}

// The same value noise as FlickerLight.value_noise.
float value_noise(float x, int salt) {
	int i = int(floor(x));
	float f = x - floor(x);
	float u = f * f * (3.0 - 2.0 * f);
	return mix(hash01(i, salt), hash01(i + 1, salt), u);
}

float cell(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float flow(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(cell(i), cell(i + vec2(1.0, 0.0)), f.x),
			mix(cell(i + vec2(0.0, 1.0)), cell(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	tint = COLOR;
	part = UV2.x;
	seed = INSTANCE_CUSTOM.z;
	int salt = int(seed);
	// Keep in step with LampGlow.flicker.
	flicker = 1.0 + (value_noise(clock * 1.7, salt) - 0.5) * 0.16
			+ (value_noise(clock * 7.5, salt + 101) - 0.5) * 0.09;
	vec3 glass = MODEL_MATRIX[3].xyz;
	vec3 to_eye = CAMERA_POSITION_WORLD - glass;
	float far = length(to_eye);
	to_eye /= max(far, 0.001);
	vec2 half_glass = INSTANCE_CUSTOM.xy;
	float reach = abs(INSTANCE_CUSTOM.w);
	vec3 centre = glass;
	vec2 corner = VERTEX.xy;
	at = corner;
	vec2 size = vec2(0.0);
	if (part < 0.5) {
		seen = 1.0 - smoothstep(halo_fade.x, halo_fade.y, far);
		// In front of the lantern, so the light lies in the air and veils its iron.
		centre += to_eye * min(half_glass.x * 2.2, far * 0.5);
		size = vec2(reach, reach * 1.2) * step(0.001, seen);
		centre.y -= reach * 0.12;
	} else if (part < 1.5) {
		seen = (1.0 - smoothstep(flame_fade.x, flame_fade.y, far)) * COLOR.a;
		// Just past the corner of the pane, wherever one looks from.
		centre += to_eye * min(half_glass.x * 1.55, far * 0.5);
		size = half_glass * vec2(0.94, 0.94) * step(0.001, seen);
	} else {
		seen = (1.0 - smoothstep(moth_fade.x, moth_fade.y, far)) * step(INSTANCE_CUSTOM.w, 0.0)
				* smoothstep(0.55, 0.9, night);
		float own = cell(vec2(seed + part * 7.0, part));
		float turn = (own > 0.5 ? 1.0 : -1.0) * clock * (1.5 + own * 1.6) + own * 6.283;
		turn += (value_noise(clock * 2.3 + own * 9.0, salt + 7) - 0.5) * 2.2;
		float out_at = half_glass.x + 0.09 + value_noise(clock * 1.4, salt + int(part) * 13) * 0.3;
		centre += vec3(cos(turn) * out_at, 0.0, sin(turn) * out_at);
		centre.y += (value_noise(clock * 2.9, salt + int(part) * 29) - 0.5) * 0.45;
		// A gust carries them off the flame and they beat their way back.
		float gust = wind_field.z * wind_field.w * (0.6 + 0.4 * sin(clock * 1.3 + own * 6.0));
		centre += vec3(wind_field.x, 0.0, wind_field.y) * gust * 0.18;
		float beat = 0.3 + 0.7 * abs(sin(clock * (23.0 + own * 9.0) + own * 4.0));
		size = vec2(0.034 * beat, 0.022) * step(0.001, seen);
	}
	vec3 view = (VIEW_MATRIX * vec4(centre, 1.0)).xyz;
	view.xy += corner * size;
	VERTEX = view;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec3 light = tint.rgb;
	// Every lamp burns towards gold, whatever the colour it casts.
	vec3 warm = mix(light, vec3(1.0, 0.62, 0.2), 0.35 * step(light.b, light.r));
	vec3 col = vec3(0.0);
	float alpha = 0.0;
	if (part < 0.5) {
		float depth = texture(depth_texture, SCREEN_UV).r;
		vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
		float soft = clamp((VERTEX.z - behind.z / behind.w) / 0.35, 0.0, 1.0);
		vec2 p = vec2(at.x, at.y * (at.y < 0.0 ? 0.82 : 1.15));
		float d = length(p);
		float angle = atan(p.y, p.x);
		// Slow curls of lit air that drift with the wind.
		vec2 drift = vec2(wind_field.x, 0.25) * clock * 0.22 * (0.4 + wind_field.z);
		float curl = flow(at * 3.2 - drift + seed);
		curl = 0.6 * curl + 0.4 * flow(at * 6.5 - drift * 1.7 - seed);
		// The four uprights of the lantern throw soft shadows: broad beams between them.
		float beams = 0.72 + 0.28 * smoothstep(-0.5, 0.8, -cos(angle * 4.0 + (curl - 0.5) * 0.9));
		float edge = max(1.0 - d * (1.0 + (curl - 0.5) * 0.45), 0.0);
		float glow = exp(-d * d * 22.0) * 0.55 + edge * edge * (0.16 + 0.30 * curl) * beams;
		// A thin painted stroke of light across the pane, as in a storybook plate.
		glow += exp(-abs(at.y - 0.1) * 26.0) * exp(-abs(at.x) * 4.5) * 0.18;
		glow *= (1.0 - smoothstep(0.8, 1.0, max(abs(at.x), abs(at.y))));
		col = mix(light, warm, exp(-d * 3.0)) * glow * halo_energy * mix(0.2, 1.0, night)
				* flicker * flicker * soft * seen;
	} else if (part < 1.5) {
		// Amber glass lit from within, deeper towards the leading so the flame stands out.
		vec2 q = abs(at) - vec2(0.72, 0.76);
		float pane = 1.0 - smoothstep(0.0, 0.2, length(max(q, vec2(0.0))));
		float near_flame = exp(-dot(at - vec2(0.0, -0.1), at - vec2(0.0, -0.1)) * 2.4);
		vec3 amber = mix(warm * vec3(0.32, 0.14, 0.05), warm * vec3(1.05, 0.55, 0.16), near_flame);
		alpha = pane * mix(0.62, 0.9, near_flame);
		col = amber * alpha * flicker;
		// The flame: a teardrop that stands on its wick and leans with the draught.
		float h = (at.y + 0.56) / (1.32 * (0.82 + (flicker - 1.0) * 1.6
				+ (flow(vec2(clock * 3.1, seed)) - 0.5) * 0.36));
		float lean = (flow(vec2(clock * 1.9, seed + 4.0)) - 0.5) * 0.34
				+ wind_field.x * wind_field.z * (0.05 + 0.12 * wind_field.w);
		float x = at.x - lean * h * h + (flow(vec2(at.y * 4.0 - clock * 4.0, seed)) - 0.5) * 0.16 * h;
		float wide = 0.43 * pow(max(1.0 - h, 0.0), 0.75) * smoothstep(-0.02, 0.3, h) * 1.35;
		float inside = 1.0 - abs(x) / max(wide, 0.001);
		float body = smoothstep(0.0, 0.22, inside) * step(0.0, h) * step(h, 1.0);
		float heart = smoothstep(0.25, 0.7, inside - h * 0.55);
		vec3 flame = mix(vec3(1.0, 0.30, 0.02), vec3(1.0, 0.66, 0.12), smoothstep(0.1, 0.5, inside));
		flame = mix(flame, vec3(1.0, 0.95, 0.72), heart);
		flame = mix(flame, vec3(0.28, 0.34, 0.8), smoothstep(0.18, 0.02, h) * 0.6);
		col = mix(col, flame * flame_energy * mix(0.75, 1.0, night) * flicker, body);
		alpha = max(alpha, body);
		// Wick and burner, a stroke of ink under the flame.
		float burner = (1.0 - smoothstep(0.26, 0.32, abs(at.x))) * (1.0 - smoothstep(0.07, 0.11, abs(at.y + 0.68)));
		col = mix(col, vec3(0.07, 0.035, 0.02), burner);
		alpha = max(alpha, burner);
		col *= seen;
		alpha *= seen;
	} else {
		// Two pairs of wings round a small dark body.
		vec2 wing = vec2(abs(at.x) - 0.5, at.y - 0.12);
		float fore = 1.0 - smoothstep(0.7, 1.0, length(wing / vec2(0.55, 0.7)));
		float hind = 1.0 - smoothstep(0.7, 1.0, length(vec2(abs(at.x) - 0.3, at.y + 0.45) / vec2(0.34, 0.45)));
		float body = 1.0 - smoothstep(0.7, 1.0, length(at / vec2(0.12, 0.75)));
		alpha = max(max(fore, hind), body) * seen;
		vec3 dust = mix(vec3(0.95, 0.76, 0.46), vec3(0.45, 0.3, 0.16), smoothstep(0.5, 0.0, abs(at.x)));
		col = mix(dust * warm * 1.35, vec3(0.1, 0.06, 0.04), body) * alpha;
	}
	ALBEDO = col;
	ALPHA = clamp(alpha, 0.0, 1.0);
}
