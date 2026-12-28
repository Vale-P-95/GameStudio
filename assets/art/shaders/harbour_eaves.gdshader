shader_type spatial;
// Drops that let go of the low edge of a roof, one after the other, each point at its own pace.
// INSTANCE_CUSTOM: metres to fall, start of its turn (0-1), pace (0-1).
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform float flow : hint_range(0.0, 1.0) = 1.0;
uniform float strength : hint_range(0.0, 1.0) = 0.55;

global uniform vec3 sky_farside;

varying float seen;

void vertex() {
	float falls = INSTANCE_CUSTOM.x;
	float lasts = sqrt(falls / 4.905);
	// The heavier the rain, the shorter the wait between a drop and the next.
	float turn = lasts + mix(2.5, 0.12, flow) * (0.4 + INSTANCE_CUSTOM.z);
	float age = fract(TIME / turn + INSTANCE_CUSTOM.y) * turn;
	float speed = 9.81 * age;
	vec3 at = MODEL_MATRIX[3].xyz - vec3(0.0, 4.905 * age * age, 0.0);
	vec3 to_eye = CAMERA_POSITION_WORLD - at;
	float far = length(to_eye);
	float pixel = far * 1.4 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	float wide = max(1.0, pixel / 0.006);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), to_eye)) * wide;
	seen = step(age, lasts) * step(0.01, flow) * (1.0 - smoothstep(22.0, 34.0, far)) / sqrt(wide);
	vec3 world = at + (side * VERTEX.x * 0.006 + vec3(0.0, VERTEX.y * (0.008 + speed / 60.0), 0.0)) * step(0.001, seen);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	ALBEDO = sky_farside * 1.4;
	ALPHA = strength * seen * sin(UV.y * PI);
}
