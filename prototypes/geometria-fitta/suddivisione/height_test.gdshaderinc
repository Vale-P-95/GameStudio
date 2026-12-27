// PROTOTYPE - NOT FOR PRODUCTION
// A height that forgives nothing: its frequency does not fit in the UV square, so the two sides
// of a seam ask for different heights; it also moves with the lod.
uniform float test_height = 0.02;
float surface_height(vec2 uv, vec3 pos, float lod) {
	float wave = sin(uv.x * 41.3 + 0.7) * sin(uv.y * 37.1 + 1.1) + 0.4 * sin(dot(pos, vec3(23.0, 31.0, 17.0)));
	return test_height * wave * (1.0 - 0.15 * clamp(lod + 6.0, 0.0, 4.0));
}
