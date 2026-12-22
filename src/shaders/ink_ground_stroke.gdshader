// A brush stroke that draws itself along UV.x (piano del combattimento, B1).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform vec4 ink : source_color = vec4(0.6, 0.02, 0.06, 1.0);
uniform vec4 wet : source_color = vec4(0.17, 0.11, 0.08, 1.0);
uniform float reveal : hint_range(0.0, 1.0) = 1.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float grain(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

void fragment() {
	float along = UV.x;
	if (along > reveal) {
		discard;
	}
	// Pressed down at the start, lifting into a dry tail at the end.
	float width = smoothstep(0.0, 0.06, along) * mix(1.0, 0.35, smoothstep(0.6, 1.0, along));
	width *= 0.82 + 0.36 * grain(vec2(along * 34.0, 0.5));
	float across = abs(UV.y - 0.5) * 2.0;
	float body = 1.0 - smoothstep(width - 0.18, width, across);
	// Bristle streaks, drier towards the tail.
	float bristle = grain(vec2(along * 18.0, UV.y * 22.0));
	body *= 1.0 - smoothstep(0.55, 0.9, bristle) * smoothstep(0.35, 1.0, along);
	// A darker, fresher head where the pen is now.
	float head = 1.0 - smoothstep(0.0, 0.07, reveal - along);
	ALBEDO = mix(ink.rgb, wet.rgb, max(smoothstep(0.55, 1.0, across) * 0.6, head * 0.5));
	ALPHA = body * ink.a;
}
