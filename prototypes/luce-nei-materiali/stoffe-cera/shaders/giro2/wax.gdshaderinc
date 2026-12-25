// PROTOTYPE - NOT FOR PRODUCTION
// Light inside a column of wax, round two: sun through the body from v2, flame by diffusion in a column. Include after
// light_path_v2.gdshaderinc.

// Mean light on a pool `wide` across for a flame of strength 1 standing `over` it, when light on a
// surface falls as cos / distance^decay (2 is nature, 1 is what the lamps of the game use).
float wax_pool_light(float wide, float over, float decay) {
	float rim = sqrt(over * over + wide * wide);
	float e = min(1.0 - decay, -0.001);
	return 2.0 * over * (pow(rim, e) - pow(over, e)) / (e * wide * wide);
}

// Light that leaves the side `below` metres under the pool, as a share of the light on the pool.
// Diffusion in a column: the slowest mode dies at the rate sqrt(k^2 + side^2) for each free path,
// where k is what the wax eats and side = 2.405 (first zero of J0) over the radius is what goes out
// all around; side^2 / rate of it is what comes out. Last line: what the pool keeps instead of
// sending back, and the quicker modes near the top. Those two were fitted on tools/test_math2.py.
vec3 wax_from_pool(vec3 wax, float path, float wide, float below) {
	vec3 k = (vec3(1.0) - wax) * (vec3(1.25) - 0.5 * wax);
	float side = 2.405 * path / (wide + 0.7 * path);
	vec3 rate = sqrt(k * k + vec3(side * side));
	vec3 out_side = side * side / rate * (0.5 * wide / path) * exp(-rate * below / path);
	return out_side * (vec3(1.0) - 0.78 * wax) * (1.0 + 0.9 * exp(-3.0 * below / wide));
}

// Lit side: light creeps round the column by some free paths. Keeps its energy.
vec3 wax_front(vec3 wax, float path, float wide, float facing) {
	return wax * wrapped_cosine(facing, min(wrap_from_radius(wax, vec3(path), wide), vec3(1.0)));
}

// Way through a column toward the light, for a point of its side: `across` is how far the light
// lies behind the side, `up` along the axis.
float wax_chord(float wide, float across, float up) {
	return 2.0 * wide * max(across, 0.0) / max(1.0 - up * up, 1e-3);
}

// Flame light that the table sends up to the side, `height` over it. The flame stands `tall` over
// the table; the part that counts is about as far from the foot as the point is high.
float wax_from_table(float tall, float height, float wide, float decay) {
	float out_at = height + wide;
	return 0.5 * tall * pow(tall * tall + out_at * out_at, -0.5 * (decay + 1.0));
}
