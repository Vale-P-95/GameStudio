// PROTOTYPE - NOT FOR PRODUCTION
// Everything that stands on the land, seen from above, without ever hiding anything: each surface
// adds one. Over a place of the ground, red - green is how many solids hold it (winding number of a
// vertical line that starts on the ground): not zero = the place is inside something.
// Blue counts what lies less than `near` metres above the ground: steps, floors, slabs (stains and cracks painted on it do not count).
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, depth_test_disabled, fog_disabled, shadows_disabled;

uniform sampler2D ground_points : filter_nearest, repeat_disable; // r: height, one texel a vertex
uniform vec3 points_window; // corner x, z, metres of a texel
uniform float near = 0.55;
uniform float counts = 1.0; // 0: this surface is not asked for
uniform float leaves = 0.0; // 1: count everything that hangs higher than a metre, in red

varying vec3 v_world;

float ground(vec2 p) {
	vec2 at = clamp((p - points_window.xy) / points_window.z, vec2(0.0), vec2(textureSize(ground_points, 0)) - 1.001);
	ivec2 i = ivec2(at);
	vec2 f = at - vec2(i);
	float a = texelFetch(ground_points, i, 0).r;
	float d = texelFetch(ground_points, i + 1, 0).r;
	if (f.x > f.y) {
		float b = texelFetch(ground_points, i + ivec2(1, 0), 0).r;
		return a + f.x * (b - a) + f.y * (d - b);
	}
	float c = texelFetch(ground_points, i + ivec2(0, 1), 0).r;
	return a + f.y * (c - a) + f.x * (d - c);
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (counts < 0.5) {
		VERTEX = vec3(0.0); // all in one point: nothing is drawn
	}
}

void fragment() {
	float over = v_world.y - ground(v_world.xz);
	if (over < 0.004) {
		discard;
	}
	if (leaves > 0.5) {
		ALBEDO = vec3(over > 1.0 ? 1.0 : 0.0, 0.0, 0.0);
	} else {
		ALBEDO = vec3(FRONT_FACING ? 1.0 : 0.0, FRONT_FACING ? 0.0 : 1.0, over < near && over > 0.03 ? 1.0 : 0.0);
	}
	ALPHA = 1.0;
}
