// What stands in the open in the harbour: the highest thing over every point, from tetti.py.

uniform sampler2D roofs : filter_linear, repeat_disable, hint_default_black;
// First corner (x, z) and side of the map (m): side 0, no map, everything is in the open.
uniform vec2 roofs_corner = vec2(-36.0, -60.0);
uniform float roofs_side = 0.0;
// Where the rain comes from, as metres of drift for each metre it falls.
uniform vec2 slant = vec2(0.09, 0.03);

float highest_over(vec2 at) {
	vec2 uv = (at - roofs_corner) / roofs_side;
	if (roofs_side <= 0.0 || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
		return -50.0;
	}
	return textureLod(roofs, uv, 0.0).r;
}

// 1 in the open, 0 under a roof, between the two along its edge, where the wind carries some in.
float open_to_rain(vec3 at, vec3 facing) {
	vec2 before = at.xz + facing.xz * 0.45;
	float sum = 0.0;
	// Two metres up the slant and a hand to each side of it.
	for (int i = 0; i < 3; i++) {
		vec2 off = -slant * 2.0 * float(i) + vec2(slant.y, -slant.x) * 2.5 * float(i - 1);
		sum += smoothstep(-1.2, -0.6, at.y + facing.y * 0.1 - highest_over(before + off));
	}
	return sum / 3.0;
}
