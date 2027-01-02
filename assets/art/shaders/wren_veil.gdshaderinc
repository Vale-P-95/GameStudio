// How much a thing hung between the lens and Wren has to fade for her to be seen: a soft outline
// around her, as the lens sees it. `LensVeil` gives the three values; at rest nothing fades.
// Draw the faded part with real transparency, not with a grain of pixels: FSR 2 would show it.
uniform vec3 veil_lens;
uniform vec3 veil_feet;
uniform float veil_share = 0.0;
// From the line through her body: nothing left nearer than the first, whole from the second (m).
const vec2 VEIL_EDGE = vec2(0.32, 0.72);
const float VEIL_TALL = 1.55;

// 0 = whole, 1 = gone. `at` is in the world.
float veil_over_wren(vec3 at) {
	vec2 way = veil_feet.xz - veil_lens.xz;
	float far = length(way);
	if (veil_share <= 0.0 || far < 0.01) {
		return 0.0;
	}
	float along = dot(at.xz - veil_lens.xz, way) / (far * far);
	if (along <= 0.0) {
		return 0.0;
	}
	// where the line of sight through this point passes beside her
	vec3 seen = veil_lens + (at - veil_lens) / along;
	vec3 body = veil_feet + vec3(0.0, clamp(seen.y - veil_feet.y, 0.2, VEIL_TALL), 0.0);
	float near = 1.0 - smoothstep(VEIL_EDGE.x, VEIL_EDGE.y, distance(seen, body));
	return veil_share * near * smoothstep(0.1, 0.3, (1.0 - along) * far);
}
