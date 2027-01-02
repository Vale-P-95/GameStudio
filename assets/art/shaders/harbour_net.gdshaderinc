// The shape of a fishing net from the few knots that SeaNet works out: smooth curves through them.
// Forward+; 16 reads of a uniform for each corner, no texture.

// As in sea_net.gd.
const int ALONG = 11;
const int DOWN = 5;

// Knots, row by row from the upper edge (m, from the middle of the net).
uniform vec3 knots[55];
// Length and height (m).
uniform vec2 size = vec2(6.0, 1.4);

vec3 knot_at(int i, int j) {
	return knots[clamp(j, 0, DOWN - 1) * ALONG + clamp(i, 0, ALONG - 1)];
}

// Catmull-Rom: through all the knots, without corners.
vec3 bend(vec3 a, vec3 b, vec3 c, vec3 d, float t) {
	return b + 0.5 * t * (c - a + t * (2.0 * a - 5.0 * b + 4.0 * c - d + t * (3.0 * (b - c) + d - a)));
}

vec3 net_at(vec2 uv) {
	vec2 at = clamp(uv, 0.0, 1.0) * vec2(float(ALONG - 1), float(DOWN - 1));
	ivec2 cell = ivec2(min(floor(at), vec2(float(ALONG - 2), float(DOWN - 2))));
	vec2 part = at - vec2(cell);
	vec3 rows[4];
	for (int j = 0; j < 4; j++) {
		int row = cell.y + j - 1;
		rows[j] = bend(knot_at(cell.x - 1, row), knot_at(cell.x, row), knot_at(cell.x + 1, row),
				knot_at(cell.x + 2, row), part.x);
	}
	return bend(rows[0], rows[1], rows[2], rows[3], part.y);
}
