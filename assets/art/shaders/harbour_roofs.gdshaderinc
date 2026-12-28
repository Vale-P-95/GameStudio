// What stands in the open in the harbour: the highest thing over every point, from tetti.py.

uniform sampler2D roofs : filter_linear, repeat_disable, hint_default_black;
// First corner (x, z) and side of the map (m): side 0, no map, everything is in the open.
uniform vec2 roofs_corner = vec2(-36.0, -60.0);
uniform float roofs_side = 0.0;
// Where the rain comes from, as metres of drift for each metre it falls.
uniform vec2 slant = vec2(0.14, 0.05);

float highest_over(vec2 at) {
	vec2 uv = (at - roofs_corner) / roofs_side;
	if (roofs_side <= 0.0 || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
		return -50.0;
	}
	return textureLod(roofs, uv, 0.0).r;
}

// 1 in the open, 0 under a roof, between the two along its edge: the higher the eaves, the farther
// in the wind carries the rain.
// `skip` 1 near the eye; far off, where the edge is thinner than a pixel or two, fewer looks do.
float open_to_rain(vec3 at, vec3 facing, int skip) {
	vec2 before = at.xz + facing.xz * 0.45;
	float here = at.y + facing.y * 0.1;
	float over = max(highest_over(before) - here, 0.0);
	if (over < 0.6) {
		return 1.0;
	}
	float sum = 0.0;
	// Drops come down the slant and, tossed by the gusts, to each side of it.
	for (int i = 0; i < 4; i += skip) {
		vec2 gust = vec2(cos(float(i) * 1.571 + 0.4), sin(float(i) * 1.571 + 0.4)) * 0.13;
		sum += smoothstep(-1.2, -0.6, here - highest_over(before - (slant + gust) * over));
	}
	return max(sum * float(skip) / 4.0, 1.0 - smoothstep(0.6, 1.2, over));
}

// How much of the sky a point sees over the roofs around it, from 0 deep in a loggia to 1.
float sky_seen(vec3 at, vec3 facing, int skip) {
	vec2 before = at.xz + facing.xz * 0.6;
	float sum = 0.0;
	float looks = 0.0;
	for (int i = 0; i < 8; i += skip) {
		float turn = float(i) * 0.785 + 0.3;
		vec2 off = vec2(cos(turn), sin(turn)) * ((i / 2 + i) % 2 == 0 ? 1.1 : 2.6);
		sum += smoothstep(-2.2, -0.8, at.y - highest_over(before + off));
		looks += 1.0;
	}
	return sum / looks;
}
