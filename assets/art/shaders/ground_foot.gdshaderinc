// Where a thing meets the ground: earth, grime or drifted snow climbs its foot with a ragged edge and
// the seam darkens, so that a wall grows out of the land instead of being set down on it. The
// height of the ground comes from the heightmap of the land (GroundFoot); no land, no change.
global uniform sampler2D foot_field : filter_linear, repeat_disable;
// x = metres on the side of the land (0 = none), y = how high it climbs (m), z = how much of the
// surface it hides, w = how far a drift rounds the corner between ground and wall.
global uniform vec4 foot_land;
// Colour of what is heaped there, and what the seam multiplies (linear).
global uniform vec3 foot_heaped;
global uniform vec3 foot_line;
const vec2 FOOT_FADE = vec2(38.0, 60.0);
const float FOOT_FLOOR = 1.8;
const float FOOT_FRONT = 0.8;
const float FOOT_SEAM = 0.10;

float foot_hash(vec2 p) {
	vec3 q = fract(p.xyx * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float foot_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(foot_hash(i), foot_hash(i + vec2(1.0, 0.0)), f.x),
		mix(foot_hash(i + vec2(0.0, 1.0)), foot_hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// For the vertex function: metres over the ground, large where nothing has to be done.
// `origin` is the height of the origin of the piece: what is set down on a paving, a quay or a deck
// a little over the terrain stands on that.
float foot_over(vec3 at, float origin) {
	if (foot_land.x <= 0.0) {
		return 99.0;
	}
	// One pixel per vertex of the terrain, and the vertex is the centre of its pixel.
	vec2 spot = at.xz / foot_land.x + 0.5 + 0.5 / vec2(textureSize(foot_field, 0));
	float ground = textureLod(foot_field, spot, 0.0).r;
	return at.y - (origin > ground && origin < ground + FOOT_FLOOR ? origin : ground);
}

// x = how much of the surface is under what is heaped, y = the seam. `over` is foot_over() of the
// vertices, `facing` the normal in the world,
// `reach` how much of the climb of the land this surface takes: a long wall has few of them, so near the ground the height is read again.
vec2 foot_touch(vec3 at, float origin, float over, vec3 facing, float reach, float from_eye) {
	if (foot_land.x <= 0.0 || over > foot_land.y + 2.5 || from_eye > FOOT_FADE.y) {
		return vec2(0.0);
	}
	float up = foot_over(at, origin);
	// A wall that holds a terrace has the high ground behind it: the one in front counts.
	float front = foot_over(at + vec3(facing.x, 0.0, facing.z) * FOOT_FRONT, origin);
	up = mix(up, front, smoothstep(0.4, 0.8, front - up));
	if (up > foot_land.y * reach * 1.6 || up < -1.0) {
		return vec2(0.0);
	}
	float shown = 1.0 - smoothstep(FOOT_FADE.x, FOOT_FADE.y, from_eye);
	// The noise lies on the ground: along a wall the edge rises and falls, it does not band.
	float broad = foot_noise(at.xz * 0.9);
	float fine = foot_noise(at.xz * 5.3 + 7.0);
	float grit = foot_noise(vec2(at.x + at.z, at.y) * 31.0);
	float top = foot_land.y * reach * (0.12 + broad * broad * 1.15 + (fine - 0.5) * 0.35);
	float heap = 1.0 - smoothstep(top * 0.82, top * 1.12 + 0.012, up + (grit - 0.5) * 0.05);
	float seam = 1.0 - smoothstep(0.0, FOOT_SEAM, up);
	// What lies flat is the floor itself: only snow settles on it, and it has no seam.
	float stands = 1.0 - smoothstep(0.6, 0.9, facing.y);
	return vec2(heap * foot_land.z * mix(stands, 1.0, foot_land.w), seam * stands) * shown;
}
