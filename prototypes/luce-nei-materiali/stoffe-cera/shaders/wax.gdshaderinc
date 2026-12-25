// PROTOTYPE - NOT FOR PRODUCTION
// Light inside a wax cylinder, in closed form. Include after light_path.gdshaderinc.

// Mean light on a pool `wide` across for a flame of strength 1 standing `over` it, when light on a
// surface falls as cos / distance^decay (2 is nature, 1 is what the lamps of the game use).
float wax_pool_light(float wide, float over, float decay) {
	float rim = sqrt(over * over + wide * wide);
	float e = min(1.0 - decay, -0.001);
	return 2.0 * over * (pow(rim, e) - pow(over, e)) / (e * wide * wide);
}

// Light that leaves the side `below` metres under the pool: light on the pool times Burley's slab.
vec3 wax_from_flame(vec3 wax, float path, float pool_light, float below) {
	return 0.65 * pool_light * slab_transmittance(wax, vec3(path), 1.1 * below);
}

// Lit side: the edge of the shadow is soft because light walks some millimetres inside.
vec3 wax_front(vec3 wax, float facing) {
	return 1.15 * wax * wrapped_cosine(facing, vec3(0.35));
}

// Shaded side: what crossed the whole body.
vec3 wax_through(vec3 wax, float path, float chord) {
	return slab_transmittance(wax, vec3(1.2 * path), chord);
}

// Way through a cylinder toward the light, for a point of its side: `across` is how far the light
// lies behind the side, `up` along the axis.
float wax_chord(float wide, float across, float up) {
	return 2.0 * wide * max(across, 0.0) / max(1.0 - up * up, 1e-3);
}
