// A firefly for GPUParticles3D (src/vfx/fireflies.tscn): a little painted beetle seen from the
// side, with a dark head and thorax, two beating wings and a lantern in the abdomen that flashes
// at its own pace. It darts in short loops around the particle and noses where it is going.
// Premultiplied alpha: the body covers, the glow adds. No texture is read.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform vec3 glow_color : source_color = vec3(0.72, 1.0, 0.3);
uniform vec3 core_color : source_color = vec3(1.0, 0.98, 0.7);
uniform vec3 body_color : source_color = vec3(0.13, 0.08, 0.05);
uniform vec3 wing_color : source_color = vec3(0.62, 0.66, 0.62);
uniform float energy : hint_range(0.0, 8.0) = 2.4;
// Radius of the dart loops (m).
uniform float dart_radius = 0.16;
// Seconds between two flashes; each insect differs by up to a third.
uniform float flash_period = 2.6;

varying flat float v_glow;
varying flat float v_beat;

float hash11(float n) {
	return fract(sin(n * 91.7) * 43758.5453);
}

void vertex() {
	float id = float(INSTANCE_ID) + 1.0;
	float seed = hash11(id);
	// Uneven loops: the sum of two turns on each axis, and its speed for the heading.
	vec3 rate = vec3(2.1, 3.1, 1.7) * (0.75 + 0.5 * hash11(id + 3.0));
	vec3 phase = vec3(seed, hash11(id + 7.0), hash11(id + 11.0)) * 6.283;
	vec3 a = TIME * rate + phase;
	vec3 b = a * 2.3 + phase.zxy;
	vec3 reach = vec3(1.0, 0.55, 1.0) * dart_radius;
	vec3 dart = (sin(a) + 0.35 * sin(b)) * reach;
	vec3 velocity = (cos(a) + 0.8 * cos(b)) * rate * reach;
	vec3 drift = vec3(wind_field.x, 0.0, wind_field.y) * wind_field.z * 0.5 * (INSTANCE_CUSTOM.y - 0.5);

	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	float along = dot(velocity, right);
	float side = along < 0.0 ? -1.0 : 1.0;
	float tilt = clamp(atan(dot(velocity, up), abs(along) + 0.25), -0.6, 0.6);
	vec3 nose = (right * cos(tilt) * side + up * sin(tilt));
	vec3 back = up * cos(tilt) - right * sin(tilt) * side;
	float size = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(nose * size, 0.0),
		vec4(back * size, 0.0),
		INV_VIEW_MATRIX[2],
		vec4(MODEL_MATRIX[3].xyz + dart + drift, 1.0)
	);

	float beat = fract(TIME / (flash_period * (0.75 + 0.6 * hash11(id + 19.0))) + seed);
	// A quick rise, a slow dying ember, never fully dark.
	v_glow = 0.14 + 0.86 * smoothstep(0.0, 0.09, beat) * exp(-max(beat - 0.09, 0.0) * 6.0);
	v_beat = sin(TIME * 41.0 + phase.x);
}

// Coverage of a soft-edged ellipse turned by `angle`.
float oval(vec2 p, vec2 centre, vec2 radius, float angle) {
	vec2 d = p - centre;
	d = vec2(d.x * cos(angle) + d.y * sin(angle), d.y * cos(angle) - d.x * sin(angle));
	float r = length(d / radius);
	return 1.0 - smoothstep(1.0 - max(fwidth(r), 0.08), 1.0 + max(fwidth(r), 0.08), r);
}

void fragment() {
	// x towards the head, y towards the back, the card spans -1..1.
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	vec2 tail = vec2(-0.17, -0.04);
	float abdomen = oval(p, tail, vec2(0.2, 0.125), 0.22);
	float thorax = oval(p, vec2(0.055, 0.015), vec2(0.12, 0.105), 0.0);
	float head = oval(p, vec2(0.19, 0.035), vec2(0.075, 0.07), 0.0);
	float lift = 0.95 + 0.55 * v_beat;
	vec2 root = vec2(0.03, 0.08);
	float near_wing = oval(p, root + vec2(-cos(lift), sin(lift)) * 0.21, vec2(0.23, 0.08), -lift);
	float far_wing = oval(p, root + vec2(-cos(lift * 0.55), sin(lift * 0.55)) * 0.19, vec2(0.21, 0.07), -lift * 0.55);

	float wings = max(near_wing * 0.55, far_wing * 0.34);
	vec3 colour = wing_color * wings;
	float cover = wings;
	float body = max(abdomen, max(thorax, head));
	// The back catches a little sky, the belly by the lantern is warmed by it.
	vec3 skin = body_color * (0.8 + 1.6 * clamp(p.y * 3.0, 0.0, 1.0));
	skin += glow_color * v_glow * 0.35 * clamp(1.0 - length(p - tail) * 3.2, 0.0, 1.0);
	float lantern = oval(p, tail + vec2(-0.045, -0.025), vec2(0.15, 0.092), 0.22);
	skin = mix(skin, mix(glow_color, core_color, v_glow) * (0.45 + energy * v_glow), lantern);
	colour = mix(colour, skin, body);
	cover = mix(cover, 1.0, body);

	// A tight bloom round the lantern, not a ball of light.
	float r = length((p - tail) * vec2(1.0, 1.2));
	float halo = pow(clamp(1.0 - r / 0.78, 0.0, 1.0), 2.6);
	colour += glow_color * halo * v_glow * energy * 0.58;
	ALBEDO = colour;
	ALPHA = cover;
}
