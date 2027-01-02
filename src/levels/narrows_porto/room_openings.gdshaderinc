// What shines straight into a room by its openings, for its surfaces (room_surface) and for the
// pictures that stand for them from afar (room_photo).
// Share of the light that shines straight in: see LitRoom.
uniform float direct = 1.0;
uniform vec3 room_heart;
// Towards the sun while it looks into the openings, or zero.
uniform vec3 sun_way;
// The openings on the wall of the sea: middle (world), half width and half height.
const int OPENINGS = 6;
uniform vec3 opening_at[OPENINGS];
uniform vec2 opening_half[OPENINGS];

// The openings themselves are not raised like what bounces: only what is left of the sky.
const float WINDOW = 0.35;

varying vec3 world_at;

// Whether the sun can be seen from here through an opening. The light shape of the shadows is a
// little smaller than the room and would let slivers of sun in under the sills.
float sees_the_sun() {
	if (sun_way.z < 0.05) {
		return 1.0;
	}
	float seen = 0.0;
	for (int i = 0; i < OPENINGS; i++) {
		float walk = (opening_at[i].z - world_at.z) / sun_way.z;
		if (walk <= 0.0) {
			return 1.0;
		}
		vec2 gap = abs(world_at.xy + sun_way.xy * walk - opening_at[i].xy) - opening_half[i];
		vec2 inside = 1.0 - smoothstep(vec2(0.02), vec2(0.05), gap);
		seen = max(seen, inside.x * inside.y);
	}
	return seen;
}

// How much of its paint a surface shows to the sun and to the lamps.
float straight_light() {
	// By the fire the lamp of the flames is the only thing that shines straight on: it is left alone.
	return mix(min(direct, 0.9), direct * sees_the_sun(), smoothstep(1.3, 2.6, distance(world_at, room_heart)));
}

// Openings mirrored in the surface: exact shapes, softer the rougher it is and the farther they are.
float mirrored_openings(vec3 way, float rough) {
	float seen = 0.0;
	if (way.z < 0.02) {
		return 0.0;
	}
	for (int i = 0; i < OPENINGS; i++) {
		float walk = (opening_at[i].z - world_at.z) / way.z;
		if (walk <= 0.0) {
			continue;
		}
		vec2 gap = abs(world_at.xy + way.xy * walk - opening_at[i].xy) - opening_half[i];
		float soft = max(rough * rough * walk * 1.6, 0.012);
		vec2 inside = 1.0 - smoothstep(vec2(-soft), vec2(soft), gap);
		vec2 share = min(vec2(1.0), opening_half[i] / soft);
		seen += inside.x * inside.y * share.x * share.y;
	}
	return min(seen, 1.0);
}
