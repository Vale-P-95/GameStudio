// On trial: harbour_shore.gdshaderinc without the sums that do not reach the picture. Only
// harbour_trials uses it, to compare and time the two on a graphics card.
// What the swell leaves behind on sand and stone: when it was last over a point, worked out from
// the same waves the sea draws, and how dark, how shiny and how foamy the point still is.

#include "res://assets/art/shaders/harbour_waves.gdshaderinc"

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

// Loose bubbles on a grid of `size` m, `share` of its cells full: single rounds, that never touch
// into a net. Seen from too far to tell them apart they are their average.
float shore_bubbles(vec2 at, float size, float share, float pixel) {
	// Too far to tell them apart: the average alone, without drawing what would be thrown away.
	if (pixel / size >= 0.8) {
		return share * 0.13;
	}
	vec2 cell = floor(at / size);
	vec2 part = at / size - cell;
	float kept = step(shore_dice(cell + 17.0), share);
	float wide = mix(0.12, 0.36, shore_dice(cell + 41.0));
	vec2 middle = vec2(0.5) + (vec2(shore_dice(cell + 3.0), shore_dice(cell + 29.0)) - 0.5) * (0.96 - 2.0 * wide);
	float away = length(part - middle);
	float soft = clamp(pixel / size, 0.04, 0.5);
	// A bubble is a bright rim round a film one sees through.
	float rim = 1.0 - smoothstep(0.0, wide * 0.4 + soft, abs(away - wide * 0.8));
	float inside = 1.0 - smoothstep(wide - soft, wide + soft, away);
	float near = kept * max(rim * 0.9, inside * 0.35) * step(away, wide + soft);
	return mix(near, share * 0.13, smoothstep(0.25, 0.8, pixel / size));
}

// Round holes in a film of foam, one to a cell of `size` m, no two alike: `open` is how wide they got
// (0-1). x: 1 in a hole, y: 1 on the lip round it. From too far to tell them apart, their average.
vec2 shore_holes(vec2 at, float size, float open, float pixel) {
	if (pixel / size >= 0.9) {
		return vec2(open * open * 0.45, 0.2 * open);
	}
	// Each row slides by its own bit, or the holes would stand in files.
	at /= size;
	at.x += shore_dice(vec2(floor(at.y), 5.0)) * 7.0;
	vec2 cell = floor(at);
	vec2 part = at - cell;
	float wide = 0.46 * clamp(open * 1.7 - shore_dice(cell + 7.0) * 1.25, 0.0, 1.0);
	vec2 middle = vec2(0.5) + (vec2(shore_dice(cell + 13.0), shore_dice(cell + 31.0)) - 0.5) * (0.98 - 2.0 * wide);
	float away = length(part - middle);
	float soft = clamp(pixel / size, 0.03, 0.5) * 0.7;
	float there = smoothstep(0.02, 0.08, wide);
	vec2 near = vec2(1.0 - smoothstep(wide - soft, wide + soft, away),
			1.0 - smoothstep(0.0, 0.07 + soft, abs(away - wide - 0.05))) * there;
	return mix(near, vec2(open * open * 0.45, 0.2 * open), smoothstep(0.3, 0.9, pixel / size));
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
	float grain = shore_noise(skin * 3.1) * 0.6 + shore_noise(skin * 11.0) * 0.4;
	float wall = 1.0 - smoothstep(0.35, 0.8, up);
	// Water creeps a little farther than the wave, by fingers.
	float edge = over - (grain - 0.3) * 0.035;
	// Above the highest any wave gets here (the biggest of its group, the longest jump) all four
	// would be passed over one by one: nothing to work out.
	if (edge >= here.g * swell * (1.0 + wall * spray_up * 1.9)) {
		return vec3(0.0);
	}
	float turns = turns_at(at.xz, here);
	float latest = floor(turns + 0.5);
	vec3 left = vec3(0.0);
	float under = 0.0;
	float pixel = max(length(px), length(py));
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
		// Less and less water towards the highest point it got to: the wet ends in a shade, not a line.
		float top = smoothstep(0.0, min(0.03, high * 0.45), high - edge);
		float reached = acos(clamp(edge / high, -1.0, 1.0));
		float since = turns - wave - unbent(reached, steep) / WAVE_TAU;
		// How much of the foam lies there yet: it settles while the last of the water draws off it.
		float laid = 1.0;
		if (since < 0.0) {
			if (turns - wave <= unbent(-reached, steep) / WAVE_TAU) {
				continue;
			}
			under = max(under, top);
			laid = 1.0 - smoothstep(0.0, 0.7, -since * period);
			since = 0.0;
		}
		float age = since * period;
		// The longer under water, the deeper it went in: so the sand dries from the top down.
		float dries = mix(drying.x, drying.y, pow(reached / (WAVE_TAU * 0.5), 0.8)) * mix(0.7, 1.3, grain);
		// Where it only licked there is little water: no line is drawn there.
		float soaked = mix(1.0, smoothstep(0.0, 0.7, reached), 0.35 + 0.5 * wall) * top;
		left.x = max(left.x, soaked * (1.0 - smoothstep(0.2, 1.0, age / dries)));
		// From a wall the film runs down at once.
		left.y = max(left.y, soaked * (1.0 - smoothstep(0.0, mix(0.5, 0.3, wall), age / dries)) * (1.0 - 0.75 * wall));
		// The foam stays where the wave turned back: a film that opens in holes and goes in a
		// few seconds, and round it loose bubbles that last longer.
		float hem = 1.0 - smoothstep(0.0, 1.5, reached);
		float worn = age * 0.34 + (1.0 - hem) * 0.45;
		// Gone by now, not there yet or on a wall: nothing to work out.
		if (worn >= 1.7 || laid <= 0.0 || wall >= 1.0) {
			continue;
		}
		vec2 away = vec2(wave * 0.37, wave * 0.61);
		// Smooth, or the holes that follow it would get torn edges.
		float patches = shore_noise(skin * 0.8 + wave * 5.0) * 0.35 + shore_noise(skin * 1.9 - wave * 3.0) * 0.4
				+ shore_noise(skin * 4.3 + wave * 11.0) * 0.25;
		// How thick it lies, 1 where the wave turned back: it thins from there and with the seconds.
		// Its upper edge and the water still under it only make it thinner: so it opens, and never blurs.
		float lies = clamp((patches - worn * 0.8 + 0.2) * 1.35, 0.0, 1.0) * (1.0 - smoothstep(0.45, 1.2, worn));
		lies *= smoothstep(0.0, 0.8, top) * laid;
		// A film with round holes of four sizes: the thinner it lies the wider they open, until only
		// the loose bubbles are left. Thinner than a tenth no film shows: no holes to cut in it.
		float froth = 0.0;
		if (lies > 0.1) {
			vec2 wavy = skin + away + (vec2(shore_noise(skin * 3.1 + 40.0), shore_noise(skin * 3.1 - 23.0)) - 0.5) * 0.15;
			float open = 1.0 - lies;
			vec2 large = shore_holes(wavy, 0.19, open * 1.2 - 0.1, pixel);
			vec2 middling = shore_holes(wavy.yx * mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)), 0.083, open * 1.25, pixel);
			vec2 small = shore_holes(wavy * mat2(vec2(0.6, 0.8), vec2(-0.8, 0.6)), 0.037, open * 0.9 + 0.3, pixel);
			vec2 tiny = shore_holes(wavy.yx, 0.0145, 0.62, pixel);
			float film = (1.0 - large.x) * (1.0 - middling.x) * (1.0 - small.x * 0.8);
			float lip = max(max(large.y, middling.y), small.y);
			float body = mix(0.36, 0.8, lies) * (1.0 - tiny.x * 0.5) + tiny.y * 0.12 + lip * 0.25;
			froth = clamp(film * body, 0.0, 0.95) * smoothstep(0.1, 0.32, lies);
		}
		float share = clamp(lies * 0.9 + smoothstep(worn * 0.6, worn * 0.6 + 0.5, patches) * 0.1 * laid, 0.0, 1.0)
				* (1.0 - smoothstep(0.9, 1.7, worn));
		if (share > 0.0) {
			float dots = shore_bubbles(skin + wave * 0.31, 0.0065, share * 0.8, pixel) * 0.5;
			dots = max(dots, shore_bubbles(skin.yx - wave * 0.17, 0.015, share * 0.3, pixel) * 0.55);
			froth += dots * (1.0 - froth);
		}
		left.z = max(left.z, froth * smoothstep(0.0, 0.25, top) * (1.0 - wall));
	}
	return vec3(max(left.x, under), max(left.y, under * (1.0 - 0.75 * wall)), left.z);
}
