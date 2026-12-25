// PROTOTYPE - NOT FOR PRODUCTION
// The matter of the ice and the sheets inside it.

// Absorption of pure ice (1/m; Warren, Picard) times the 18 metres of real glacier that one metre
// of storybook glacier stands for. The bubbles scatter 0.15 (clear) or 1.2 (white) per metre.
// The green absorbs a third less than the real one (0.0636): the glacier of the game is sea green.
const float ICE_SPAN = 1.6;
const float ICE_WEDGE = 8.0;
const float METRE = 18.0;
const vec3 ABSORBS = vec3(0.135, 0.045, 0.0204);
// Colour of endless ice: (1-q)/(1+q), q = sqrt(g / (g + s)).
const vec3 CLEAR_ICE = vec3(0.1849, 0.3509, 0.4862);
const vec3 WHITE_ICE = vec3(0.5176, 0.6806, 0.7713);
const vec3 CLEAR_TURNS = METRE * (ABSORBS + 0.15);
const vec3 WHITE_TURNS = METRE * (ABSORBS + 1.2);
// k of body_transmittance over the free path: (1 - A)(1.25 - A / 2), per metre.
const vec3 CLEAR_FALL = (1.0 - CLEAR_ICE) * (1.25 - 0.5 * CLEAR_ICE) * CLEAR_TURNS;
const vec3 WHITE_FALL = (1.0 - WHITE_ICE) * (1.25 - 0.5 * WHITE_ICE) * WHITE_TURNS;
// Metres between the far side of the ice and where its shadow starts.
const float SHADOW_CLEAR = 0.03;
// Sun that comes in by the facets nearby and finds a sheet turned the right way, share of the full
// sun. A choice and not a measure: the baked path only knows the ray that ends here.
const float SIDE_LIGHT = 0.40;
const float EDGE_WIDE = 0.022;

varying vec3 sun_out;
varying vec3 lamp_paint;

// Metres of ice toward `way`, the unit direction of the world carried into the mesh and NOT made
// unit again: v = inverse(M) w. Metres of the mesh over |v| are metres of the world.
float ice_metres(vec4 field, vec3 way) {
	float s = dot(field.xyz, way);
	float vv = dot(way, way);
	return (s + sqrt(s * s + field.w * field.w * vv)) / vv;
}

const float BEAM_LOST = 0.85;

// body_transmittance of light_path_v2 for a wide body, with what never changes worked out above,
// less most of the straight beam exp(-turns depth), which goes on along the sun and never turns to
// the eye: a thin clear pane glows little, a thin pane full of bubbles glows. The rough skin turns
// the rest.
vec3 ice_through(vec3 endless, vec3 fall, vec3 turns, float depth) {
	vec3 e = exp(-fall * depth);
	vec3 a2 = endless * endless;
	vec3 beam = exp(-turns * depth);
	vec3 dive = (1.0 - beam) * (0.25 + 0.18 * fall / turns) * min(6.5 * endless, vec3(1.0));
	return max((1.0 - a2) * e / (1.0 - a2 * e * e) * (1.0 + dive) - BEAM_LOST * beam, vec3(0.0));
}

// --- Sheets -----------------------------------------------------------------------------------------

// A turned grid of cells 0.4 m wide, so that no side of it lies along the axes of a piece.
const float CELL = 0.4;
const mat3 CELL_TURN = mat3(vec3(0.7071, 0.4082, 0.5774), vec3(-0.6124, 0.7806, 0.1261), vec3(-0.3536, -0.4732, 0.8069));
const int SHEET_CELLS = 3;

vec3 cell_dice(vec3 cell) {
	vec3 p = fract(cell * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

// Every cell may hold one flat crack with its own place and tilt, cut by the walls of the cell.
// `from`, `way`, `sun` in the turned frame, `far` = metres of ice ahead of the eye.
vec4 ice_sheets(vec3 from, vec3 way, vec3 sun, float far, float away, float grain) {
	vec3 p = from / CELL;
	vec3 cell = floor(p);
	vec3 inside = p - cell;
	vec3 slow = 1.0 / way;
	vec3 side = sign(way);
	vec3 next = (max(side, vec3(0.0)) - inside) * slow; // where the ray leaves the cell, per axis
	vec3 stride = abs(slow);
	float pixel = 1.0 / max(away * (0.0016 / CELL), 0.012);
	float open = 1.0;
	vec4 sum = vec4(0.0);
	int cells = away < 30.0 ? SHEET_CELLS : 1;
	float reach = far / CELL;
	// Seen from afar the facets of the piece speak louder than what is inside.
	float calm = max(1.0 - away * 0.035, 0.4) * clamp(3.0 - away * 0.015, 0.0, 1.0);
	for (int i = 0; i < cells; i++) {
		vec3 dice = cell_dice(cell);
		vec3 tilt = normalize(dice.yzx - 0.5);
		float leave = min(next.x, min(next.y, next.z));
		float across = dot(tilt, way);
		// The sheet passes near the middle of its cell.
		vec3 middle = cell + 0.35 + 0.3 * dice;
		float t = dot(tilt, middle - p) / across;
		vec3 q = abs(p + way * t - cell - 0.5);
		// Signed distance from the border of the sheet, one pixel soft; the grain chips it.
		float edge = 0.5 - max(q.x, max(q.y, q.z)) - grain * 0.10;
		float seen = clamp(edge * pixel, 0.0, 1.0) * clamp(t * pixel, 0.0, 1.0) * clamp((reach - t) * 4.0, 0.0, 1.0);
		// Past 50 degrees a crack is a whole mirror, before that a thin film.
		float film = seen * open * mix(0.80, 0.22, clamp((abs(across) - 0.5) * 4.0, 0.0, 1.0)) * calm;
		vec3 bounced = way - tilt * (2.0 * across);
		float hit = max(dot(bounced, sun) - 0.72, 0.0) * 3.6;
		sum += film * vec4(1.0, t * CELL, hit * hit * 3.0, 0.74 + 0.46 * dot(bounced, CELL_TURN[1]));
		open -= film;
		// On to the next cell through the nearest wall.
		vec3 wall = step(next, vec3(leave));
		cell += side * wall;
		next += stride * wall;
	}
	sum.yw /= max(sum.x, 0.001);
	return sum;
}
