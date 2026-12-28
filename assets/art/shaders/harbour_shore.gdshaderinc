// What the swell leaves behind on sand and stone: when it was last over a point, worked out from
// the same waves the sea draws, and how dark, how shiny and how foamy the point still is.

#include "res://assets/art/shaders/harbour_waves.gdshaderinc"

// Cells with bright walls, as in the sea: the foam left on the sand. Black: no foam.
uniform sampler2D shore_lace : filter_linear_mipmap, repeat_enable, hint_default_black;
// Soft bumps (the ripples of the sea): its threads.
uniform sampler2D shore_grain : filter_linear_mipmap, repeat_enable, hint_default_black;
// Seconds to dry again where the wave only just got to, and where it stood the longest: 0 and nothing
// gets wet.
uniform vec2 drying = vec2(4.0, 17.0);
// How far a wave jumps up a wall over its own height.
uniform float spray_up : hint_range(0.0, 3.0) = 1.1;

// Waves still worth remembering: older than these even the wettest sand is dry.
const int REMEMBERED = 4;
// Higher than this over the still sea no wave of the harbour gets (m).
const float NEVER_WET = 1.4;

float shore_dice(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

float shore_noise(vec2 at) {
	vec2 cell = floor(at);
	vec2 part = fract(at);
	part *= part * (3.0 - 2.0 * part);
	return mix(mix(shore_dice(cell), shore_dice(cell + vec2(1.0, 0.0)), part.x),
			mix(shore_dice(cell + vec2(0.0, 1.0)), shore_dice(cell + vec2(1.0, 1.0)), part.x), part.y);
}

// Where in its turn (rad) a wave as `steep` as in swell_height stands at the angle `drawn`.
float unbent(float drawn, float steep) {
	float angle = drawn * 0.8;
	for (int i = 0; i < 4; i++) {
		float off = angle + steep * (0.5 * sin(angle) + 0.45 * cos(angle)) - drawn;
		angle -= off / (1.0 + steep * (0.5 * cos(angle) - 0.45 * sin(angle)));
	}
	return angle;
}

// x: how dark with water, y: how much film shines on it, z: foam left behind. `up` is 1 on level
// ground and 0 on a wall, `skin` a point on the surface (m) for its grain.
vec3 shore_at(vec3 at, vec2 skin, float up) {
	vec2 px = dFdx(skin);
	vec2 py = dFdy(skin);
	float over = at.y - sea_level;
	if (over > NEVER_WET || drying.y <= 0.0) {
		return vec3(0.0);
	}
	vec4 here = sea_at(at.xz);
	float turns = turns_at(at.xz, here);
	float grain = shore_noise(skin * 3.1) * 0.6 + shore_noise(skin * 11.0) * 0.4;
	float wall = 1.0 - smoothstep(0.35, 0.8, up);
	// Water creeps a little farther than the wave, by fingers.
	float edge = over - (grain - 0.3) * 0.035;
	float latest = floor(turns + 0.5);
	vec3 left = vec3(0.0);
	bool covered = false;
	for (int i = 0; i < REMEMBERED; i++) {
		float wave = latest - float(i);
		float high = here.g * swell * group_at(at.xz, wave + 0.1);
		float steep = clamp(high / max(max(sea_level - here.a, 0.0) * 0.4, 0.05), 0.0, 1.0);
		// A new throw for each wave: no two leave the same line on a wall.
		float jump = shore_noise(vec2(skin.x * 1.7 + wave * 7.3, wave * 3.1)) * 0.65
				+ shore_noise(vec2(skin.x * 6.1 - wave * 4.7, wave * 1.9)) * 0.35;
		high *= 1.0 + wall * spray_up * (0.3 + 1.6 * jump * jump);
		if (high < 0.004 || edge >= high) {
			continue;
		}
		float reached = acos(clamp(edge / high, -1.0, 1.0));
		float since = turns - wave - unbent(reached, steep) / WAVE_TAU;
		if (since < 0.0) {
			covered = covered || turns - wave > unbent(-reached, steep) / WAVE_TAU;
			continue;
		}
		float age = since * period;
		// The longer under water, the deeper it went in: so the sand dries from the top down.
		float dries = mix(drying.x, drying.y, pow(reached / (WAVE_TAU * 0.5), 0.8)) * mix(0.7, 1.3, grain);
		// Where it only licked there is little water: no line is drawn there.
		float soaked = mix(1.0, smoothstep(0.0, 0.7, reached), 0.35 + 0.5 * wall);
		left.x = max(left.x, soaked * (1.0 - smoothstep(0.2, 1.0, age / dries)));
		// From a wall the film runs down at once.
		left.y = max(left.y, soaked * (1.0 - smoothstep(0.0, mix(0.5, 0.3, wall), age / dries)) * (1.0 - 0.75 * wall));
		// The foam stays where the wave turned back, and breaks up from the inside.
		float hem = 1.0 - smoothstep(0.0, 1.5, reached);
		float worn = age * 0.42 + (1.0 - hem) * 0.55;
		// Clots that thin out into threads, never cells: a thread runs where a soft noise crosses its
		// middle, and the noise is bent first by another, so that no two are alike.
		vec2 away = vec2(wave * 0.37, wave * 0.61);
		vec2 bent = skin + (textureGrad(shore_grain, skin * 0.21 + away, px * 0.21, py * 0.21).xy - 0.5) * 1.1;
		vec2 broad = textureGrad(shore_grain, bent * 0.34 + away, px * 0.34, py * 0.34).xy * 2.6 - 1.3;
		vec2 fine = textureGrad(shore_grain, bent.yx * 0.93 - away, px.yx * 0.93, py.yx * 0.93).xy * 2.6 - 1.3;
		float threads = max(1.0 - smoothstep(0.0, 0.05, abs(broad.x + fine.y * 0.3)),
				(1.0 - smoothstep(0.0, 0.055, abs(fine.x + broad.y * 0.4))) * 0.75);
		float clots = smoothstep(0.0, 0.16, broad.y + fine.x * 0.8 + 0.1 - worn * 0.6);
		// Whole patches go before others, and tiny bubbles eat into what is left.
		float patches = shore_noise(skin * 0.8 + wave * 5.0) * 0.6 + shore_noise(skin * 2.9 - wave * 3.0) * 0.4;
		float alive = smoothstep(worn, worn + 0.16, patches + fine.y * 0.35 + 0.06);
		float strung = smoothstep(worn * 0.8, worn * 0.8 + 0.2, patches + fine.y * 0.2 + 0.14);
		float eaten = 0.55 + 0.45 * smoothstep(0.12, 0.5, textureGrad(shore_lace, bent * 5.3, px * 5.3, py * 5.3).r + 0.2 - worn * 0.3);
		float froth = max(clots * alive, threads * 0.8 * strung) * eaten * (1.0 - smoothstep(0.45, 1.0, worn));
		left.z = max(left.z, froth * smoothstep(0.0, 0.25, reached) * (1.0 - wall));
	}
	return covered ? vec3(1.0, 1.0 - 0.75 * wall, 0.0) : left;
}
