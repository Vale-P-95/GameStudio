// Flames with a body, walked through by the eye. Each lick leaves a log, narrows, speeds up as it
// climbs because hot air is light, tears off and burns out. The gas glows by its own heat and hides
// almost nothing: the stone behind stays visible, and where the flame is thick it is brighter.
// The faces towards the eye are drawn, so that whoever stands before the fire hides it; the back
// ones sink into the stones of the hearth and with them went the flames.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler3D noise : filter_linear, repeat_enable;
uniform vec3 extent = vec3(0.46, 0.5, 0.34);
uniform float level = 1.0;
uniform float clock = 0.0;
uniform float brightness = 2.0;

const int STEPS = 44;
// Where the logs cross: the licks start from here (share of the half width and depth) and climb to
// this share of the height.
const int LICKS = 9;
const vec4 LICK[LICKS] = {
	vec4(0.02, 0.05, 1.00, 0.40), vec4(-0.42, 0.12, 0.72, 0.30), vec4(0.40, -0.10, 0.80, 0.32),
	vec4(-0.14, -0.48, 0.62, 0.27), vec4(0.22, 0.48, 0.58, 0.27), vec4(-0.68, -0.22, 0.36, 0.20),
	vec4(0.78, 0.55, 0.34, 0.17), vec4(-0.72, 0.62, 0.40, 0.18), vec4(0.08, 0.86, 0.38, 0.19)};

varying vec3 at;

void vertex() {
	at = VERTEX;
}

// Colour of soot at a heat between 0 (1100 K) and 1 (1900 K): a black body, not a red cartoon.
vec3 hot(float heat) {
	vec3 low = vec3(1.0, 0.13, 0.008);
	vec3 mid = vec3(1.0, 0.21, 0.018);
	vec3 high = vec3(1.0, 0.38, 0.06);
	vec3 color = heat < 0.5 ? mix(low, mid, heat * 2.0) : mix(mid, high, heat * 2.0 - 1.0);
	// The light of a body grows much faster than its heat.
	return color * mix(0.10, 1.0, pow(heat, 2.8));
}

// How much burning gas there is at `p` (metres from the middle of the bed) and how hot: x, y.
vec2 burning(vec3 p, float tall[LICKS]) {
	float y = p.y / extent.y;
	if (y < 0.0) {
		return vec2(0.0);
	}
	// Air that climbs from rest: the higher, the faster, so the shapes stretch on their way up.
	float climb = sqrt(p.y + 0.015) * 1.25 - clock * 1.05;
	vec3 swirl = textureLod(noise, vec3(p.x * 1.5, climb * 0.62, p.z * 1.5), 0.0).xyz - 0.5;
	vec3 fine = textureLod(noise, vec3(p.x * 4.2 + 0.3, climb * 1.55, p.z * 4.2), 0.0).yzw - 0.5;
	float loose = smoothstep(0.02, 0.75, y);
	vec2 q = p.xz + swirl.xz * 0.34 * loose * extent.x + fine.xz * 0.22 * loose * extent.x;
	float gas = 0.0;
	for (int i = 0; i < LICKS; i++) {
		vec4 lick = LICK[i];
		float v = y / tall[i];
		if (v > 1.35) {
			continue;
		}
		// The hotter gas in the middle drags the side licks towards it.
		vec2 root = lick.xy * extent.xz * 0.5 * mix(1.0, 0.45, smoothstep(0.0, 0.9, y));
		float wide = lick.w * extent.x * 0.5 * mix(0.75, 1.0, smoothstep(0.0, 0.16, v)) * (1.0 - 0.80 * smoothstep(0.15, 1.25, v));
		float gap = length(q - root) / max(wide, 0.004);
		gas = max(gas, (1.0 - gap) * (1.0 - smoothstep(0.75, 1.35, v)));
	}
	// Cold air bites in from the sides and tears the tips off.
	gas -= smoothstep(0.10, 1.0, y) * max(0.42 + (swirl.y + fine.y * 1.1) * 1.6, 0.05);
	gas = clamp(gas * 1.7, 0.0, 1.0);
	float heat = clamp(gas * (1.05 - 0.45 * y) + 0.10, 0.0, 1.0);
	// Nothing may reach the lid of the box, or the flame ends in a straight cut.
	gas *= 1.0 - smoothstep(1.15, 1.45, y);
	return vec2(smoothstep(0.10, 0.24, gas), heat);
}

void fragment() {
	vec3 eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vec3 way = at - eye;
	way = normalize(way);
	vec3 room = extent * 0.75;
	vec3 turned = 1.0 / (way + vec3(1e-6));
	vec3 a = (-room - eye) * turned;
	vec3 b = (room - eye) * turned;
	vec3 near3 = min(a, b);
	float near = max(max(near3.x, max(near3.y, near3.z)), 0.0);
	vec3 far3 = max(a, b);
	float leaves = min(far3.x, min(far3.y, far3.z));
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float wall = length(behind.xyz / behind.w);
	float far = min(leaves, wall);
	float walk = (far - near) / float(STEPS);
	vec3 light = vec3(0.0);
	float seen = 1.0;
	// Each lick breathes on its own: the same for the whole picture, asked once.
	float tall[LICKS];
	for (int i = 0; i < LICKS; i++) {
		float own = textureLod(noise, vec3(float(i) * 0.37, clock * 0.31 + float(i) * 0.61, 0.5), 0.0).x;
		tall[i] = LICK[i].z * mix(0.55, 1.25, smoothstep(0.25, 0.75, own)) * level;
	}
	if (walk > 0.0) {
		float shift = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		for (int i = 0; i < STEPS; i++) {
			vec3 p = eye + way * (near + (float(i) + shift) * walk);
			p.y += room.y;
			vec2 gas = burning(p, tall);
			if (gas.x <= 0.0) {
				continue;
			}
			float thick = gas.x * walk / extent.x;
			light += seen * hot(gas.y) * thick * 3.4;
			// Blue at the foot, where the wood gas burns clean before the soot is born.
			light += seen * vec3(0.03, 0.09, 0.32) * gas.x * thick * 1.6 * (1.0 - smoothstep(0.0, 0.10, p.y / extent.y));
			seen *= exp(-thick * 2.4);
		}
	}
	ALBEDO = light * brightness * mix(0.75, 1.15, (level - 0.62) / 0.63);
	ALPHA = (1.0 - seen) * 0.7;
}
