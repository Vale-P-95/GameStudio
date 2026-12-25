// A print pressed in the snow, dug by the light on a flat card (src/levels/dressing/snow_tracks.gd).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;

#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"

// 0 wolf, 1 boot, 2 runners of a sled.
uniform int shape = 0;
uniform vec3 hollow_color : source_color = vec3(0.24, 0.40, 0.62);
uniform vec3 rim_color : source_color = vec3(0.80, 0.88, 0.95);
uniform float depth = 0.55;
uniform float fade_from = 35.0;
uniform float fade_to = 70.0;

float pad(vec2 at, vec2 middle, vec2 size) {
	return 1.0 - smoothstep(0.55, 1.10, length((at - middle) / size));
}

// How deep the snow is pressed (0-1); the print points to -y of the card.
float pressed(vec2 at) {
	if (shape == 0) {
		float deep = pad(at, vec2(0.0, 0.34), vec2(0.40, 0.32));
		deep = max(deep, pad(at, vec2(-0.56, -0.10), vec2(0.18, 0.26)));
		deep = max(deep, pad(at, vec2(0.56, -0.10), vec2(0.18, 0.26)));
		deep = max(deep, pad(at, vec2(-0.21, -0.46), vec2(0.18, 0.28)));
		return max(deep, pad(at, vec2(0.21, -0.46), vec2(0.18, 0.28)));
	}
	if (shape == 1) {
		// One hole: broad sole, narrower heel, and between them the snow that the boot dragged down.
		float sole = 1.0 - smoothstep(0.35, 1.15, length((at - vec2(0.0, -0.30)) / vec2(0.66, 0.62)));
		float heel = 1.0 - smoothstep(0.35, 1.15, length((at - vec2(0.0, 0.48)) / vec2(0.54, 0.46)));
		return clamp(sole + heel * (1.0 - sole * 0.4), 0.0, 1.0);
	}
	return 1.0 - smoothstep(0.04, 0.13, abs(abs(at.x) - 0.72));
}

void fragment() {
	vec2 at = UV * 2.0 - 1.0;
	float deep = pressed(at);
	float step_side = 0.05;
	vec2 slope = vec2(pressed(at + vec2(step_side, 0.0)), pressed(at + vec2(0.0, step_side)));
	slope = (slope - deep) / step_side * 0.16;
	vec3 bent = normalize(NORMAL + TANGENT * slope.x - BINORMAL * slope.y);
	NORMAL = bent;
	ALBEDO = mix(rim_color, hollow_color, smoothstep(0.25, 0.80, deep));
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	float near = 1.0 - smoothstep(fade_from, fade_to, length(VERTEX));
	// From afar the runners would shrink to two ruled lines.
	near *= shape == 2 ? 1.0 - smoothstep(10.0, 34.0, length(VERTEX)) : 1.0;
	ALPHA = smoothstep(0.02, shape == 1 ? 0.85 : 0.45, deep) * near * mix(0.6, 1.0, depth);
}
