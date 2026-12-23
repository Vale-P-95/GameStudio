// The squonk going to water, shared by its skin and its tears: the body sags from the top,
// spreads on the ground and trembles like a drop before it gives way.

uniform float melt : hint_range(0.0, 1.0) = 0.0;
uniform float body_height = 0.23;

float melt_noise(vec3 p) {
	return 0.5 + 0.17 * (sin(p.x * 61.0 + p.y * 23.0) + sin(p.z * 47.0 - p.x * 19.0) + sin(p.y * 71.0 + p.z * 29.0));
}

// How far a point has run down: the low parts go first, in tongues.
float melt_run(vec3 p) {
	float height = clamp(p.y / body_height, 0.0, 1.2);
	return smoothstep(0.0, 1.0, clamp(melt * 1.75 - height * 0.45 - melt_noise(p) * 0.3, 0.0, 1.0));
}

vec3 melt_vertex(vec3 p, vec3 normal, float run, float time) {
	float tremble = melt * (1.0 - melt) * 4.0;
	p += normal * (sin(p.y * 95.0 - time * 11.0) + sin(p.z * 70.0 + time * 8.0)) * 0.0013 * tremble;
	p.xz *= 1.0 + run * (0.32 + 0.3 * melt_noise(p.zyx));
	p.y = mix(p.y, 0.004 + p.y * 0.05, run);
	return p;
}
