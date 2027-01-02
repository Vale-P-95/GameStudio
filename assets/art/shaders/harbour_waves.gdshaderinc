// The swell of a harbour, read from a map of how the waves travel (tools/blender/narrows_porto/
// mare.py): the sea draws it and the sand under it knows from it when it was last wet.

global uniform float water_time;
// Height of the still sea (m): HarbourSea alone tells it, and every shader follows the tide.
global uniform float sea_level;

// R: when the swell gets here (s), G: how high, for each metre it has out at sea, B: how much it
// breaks here, A: height of the bed (m).
uniform sampler2D sea_map : filter_linear, repeat_disable;
// First corner of the map (x, z) and its side (m).
uniform vec2 map_corner = vec2(-150.0);
uniform float map_side = 256.0;
// Half the height of the swell out at sea (m), its period (s), and where and how fast it goes.
uniform float swell = 0.22;
uniform float period = 5.5;
uniform vec2 swell_way = vec2(0.97, -0.24);
uniform float swell_speed = 7.467;

const float WAVE_TAU = 6.2831853;

// The map at a point. Past its edge the swell goes on straight over the open sea.
vec4 sea_at(vec2 at) {
	vec2 low = map_corner + 1.0;
	vec2 inside = clamp(at, low, low + map_side - 2.0);
	vec4 here = textureLod(sea_map, (inside - map_corner) / map_side, 0.0);
	here.r += dot(at - inside, normalize(swell_way)) / swell_speed;
	return here;
}

// Turns of the swell at a point: whole at the crest.
float turns_at(vec2 at, vec4 here) {
	// No crest is a straight line from one end of the sea to the other.
	float bend = sin(at.x * 0.031 - at.y * 0.052) * 0.05 + sin(at.y * 0.023 + at.x * 0.013) * 0.07;
	return (water_time - here.r) / period + bend;
}

// Crests come in groups: some waves are higher than others, and not all along their length.
float group_at(vec2 at, float turns) {
	float along = dot(at, vec2(-swell_way.y, swell_way.x));
	return 0.78 + 0.22 * sin(turns * 0.9 + along * 0.06) * cos(turns * 0.37 - along * 0.035 + 1.0);
}

// Height of the swell. `steep` is 0 in the open and 1 where it is about to break: the crest gets
// sharp and its front rises faster than its back falls.
float swell_height(vec2 at, vec4 here, out float turns) {
	turns = turns_at(at, here);
	float depth = max(sea_level - here.a, 0.0);
	float high = here.g * swell * group_at(at, turns);
	float steep = clamp(high / max(depth * 0.4, 0.05), 0.0, 1.0);
	float angle = fract(turns) * WAVE_TAU;
	angle += steep * (0.5 * sin(angle) + 0.45 * cos(angle));
	return high * cos(angle);
}
