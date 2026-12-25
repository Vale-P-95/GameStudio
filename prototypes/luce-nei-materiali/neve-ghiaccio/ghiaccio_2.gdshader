// PROTOTYPE - NOT FOR PRODUCTION
// Glacier ice, second round. The sun crosses the ice for the metres written on the vertices; inside
// there are real sheets of cracks and bubbles, each at its own place with its own tilt, found by
// walking the bent ray of the eye through a grid of cells. Nothing is emitted.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://comune/light_path_v2.gdshaderinc"
#include "res://floe_triplanar.gdshaderinc"
#include "res://ghiaccio_2.gdshaderinc"

uniform sampler2D ice_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ice_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.0;
// 1 / linear mean of the albedo texture.
uniform vec3 one_over_mean = vec3(23.8, 4.55, 2.0);
uniform vec3 to_sun = vec3(0.0, 1.0, 0.0);
uniform vec3 sky_light = vec3(0.3);
// Sun thrown back by the snow on the ground: its colour x energy x height x 0.85 x the share of the
// ground that is not in the shade of the piece itself (0.15).
uniform vec3 snow_light = vec3(0.0);
uniform vec3 snow_colour : source_color = vec3(0.90, 0.94, 0.98);
// Keeps the noon as bright as today, whose glow was added on top; the red a little less, so that
// the pale tips stay ice under a violet sky.
uniform vec3 paint_gain = vec3(1.12, 1.34, 1.40);

varying vec3 at;
varying vec3 facing_out;
// Sun that comes out here after the ice, where it is clear and where it is full of bubbles.
varying vec3 sun_clear;
varying vec3 sun_white;
varying vec3 sky_through;
varying vec3 wedge;
// x: metres of ice ahead of the eye, y: open sky, z: sun on this face, before the bump.
varying vec3 told;
varying flat vec3 sun_cells;

void vertex() {
	mat3 turn = mat3(MODEL_MATRIX);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 stretch = vec3(dot(turn[0], turn[0]), dot(turn[1], turn[1]), dot(turn[2], turn[2]));
	vec3 normal = normalize(turn * (NORMAL / stretch));
	facing_out = normal;
	vec4 field = path_chord_unpack(CUSTOM0, ICE_SPAN);
	if (IN_SHADOW_PASS && PROJECTION_MATRIX[3][3] > 0.5) {
		// In the shadow map of the sun the ice stands at its far side: it shades the world behind
		// it, and a point on its back still knows whether a cliff stands in front of the sun. The
		// faces that look at the sun are sent out of the way; the back ones, drawn because the
		// piece casts double sided, go to the last skin when the piece is made of many.
		vec3 along = -INV_VIEW_MATRIX[2].xyz;
		float more = ice_metres(field, along * turn / stretch);
		more = dot(normal, along) < 0.0 ? more * 1.5 + 1.0 : max(more - 0.10, 0.0) + SHADOW_CLEAR;
		VERTEX += (along * turn / stretch) * more;
	} else {
		vec3 way = to_sun * turn / stretch;
		float facing = dot(normal, to_sun);
		float depth = ice_metres(field, way);
		// What falls on the far face goes in slanted, a quarter of it is thrown back by the skin.
		float enters = (max(-facing, 0.0) * 0.9 + 0.1) * 0.75 * smoothstep(0.05, -0.30, facing);
		sun_clear = ice_through(CLEAR_ICE, CLEAR_FALL, CLEAR_TURNS, depth) * enters;
		sun_white = ice_through(WHITE_ICE, WHITE_FALL, WHITE_TURNS, depth) * enters;
		sky_through = ice_through(CLEAR_ICE, CLEAR_FALL, CLEAR_TURNS,
				ice_metres(field, vec3(0.0, 1.0, 0.0) * turn / stretch)) * (0.6 - 0.35 * normal.y);
		vec3 ahead = normalize(at - CAMERA_POSITION_WORLD) * 0.8 - normal * 0.6;
		told = vec3(ice_metres(field, ahead * turn / stretch), CUSTOM1.w, max(facing, 0.0));
		// Smallest stretch: the wedge is thinnest across it.
		wedge = CUSTOM1.xyz * CUSTOM1.xyz * (ICE_WEDGE * sqrt(min(stretch.x, min(stretch.y, stretch.z))));
		sun_cells = CELL_TURN * to_sun;
	}
}

void fragment() {
	vec3 normal = normalize(facing_out);
	vec3 share = normal * normal;
	share *= share * share;
	share /= share.x + share.y + share.z;
	vec3 to_eye = CAMERA_POSITION_WORLD - at;
	float away = length(to_eye);
	vec3 eye = to_eye / away;
	vec3 p = at * (-1.0 / metres);
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 tex = three_ways(ice_albedo, p, dx, dy, share).rgb;
	vec3 bump = three_bumps(ice_normal, p, dx, dy, share);
	vec3 bent = normalize(normal + bump * 1.4);
	NORMAL = mat3(VIEW_MATRIX) * bent;

	// One mask for the whole matter: the more bubbles, the whiter and the less deep.
	float bubbles = clamp((tex.r - 0.03) * 2.6, 0.0, 1.0);
	vec3 paint = COLOR.rgb * paint_gain;
	vec3 body = mix(paint * mix(vec3(1.0), min(tex * one_over_mean, vec3(2.4)), 0.5), tex * 1.5, 0.18);
	// A shoulder and not a cut, or the veins vanish on the pale tips.
	body = min(body, vec3(2.0));
	body -= body * body * 0.25;
	vec3 glass = body * 1.1 + 0.10;
	body += WHITE_ICE * (bubbles * 0.09);

	float lean = max(dot(bent, to_sun), 0.0);
	vec3 crossed = mix(sun_clear, sun_white, bubbles);
	vec3 sun = body * lean + crossed * 1.25;
	// Ice around ice sends its light back: the more closed the place, the more of it.
	vec3 sky = body * (1.27 - 0.22 * told.y) + sky_through;

	// The bent ray of the eye goes from cell to cell and meets the sheets.
	float cosine = max(dot(normal, eye), 0.05);
	vec3 inward = refract(-eye, normal, 1.0 / 1.31);
	vec4 met = ice_sheets(CELL_TURN * at, CELL_TURN * inward, sun_cells, told.x, away, tex.r);
	// met: share of the view stopped by sheets, metres down, flash of the sun, look at the sky.
	vec3 back_home = exp(-CLEAR_FALL * met.y) * glass;
	vec3 lit = crossed + told.z * 0.8;
	sun = sun * (1.0 - 0.6 * met.x) + back_home * (lit * (0.8 * met.x) + (sun_white * 1.5 + told.z + SIDE_LIGHT) * met.z);
	sky = sky * (1.0 - 0.75 * met.x) + back_home * (met.w * met.x);

	// At a crease the ice is thin: light goes straight through it, white first, then sea green.
	float thin = min(wedge.x, min(wedge.y, wedge.z));
	float pixel = max(away * 0.0024, EDGE_WIDE);
	float crisp = max(1.0 - thin / pixel, 0.0) * (EDGE_WIDE / pixel);
	vec3 rim = (exp(-CLEAR_FALL * 2.0 * thin) * 0.25 + crisp * 0.6) * (1.0 - body);
	sun += rim * (0.5 * told.z + crossed);
	// Never more than what falls from the sky.
	sky = min(sky + rim * 0.8, vec3(1.0));

	// What the wet skin mirrors of the sky, taken away from what goes in.
	float graze = 1.0 - cosine;
	float mirror = graze * graze;
	mirror = 0.02 + 0.6 * mirror * mirror * graze;
	sky = mix(sky, vec3(1.0), mirror);
	sun *= 1.0 - mirror;

	// Frost lies where the sky is open above, in the grain of the picture.
	float snow = clamp((normal.y + tex.g * 0.5 - 0.96) * 7.0, 0.0, 1.0) * 0.9;
	sun = mix(sun, snow_colour * lean, snow);
	sky = mix(sky, snow_colour * (0.5 + 0.5 * normal.y), snow);

	// Everything above already carries its colour: white paint, so nothing is tinted twice.
	ALBEDO = vec3(1.0);
	// The glint of the sun on the skin is worked out here, once: in light() it cost 250 more.
	float rough = mix(0.16, 0.8, snow);
	float a2 = rough * rough;
	a2 *= a2;
	float nh = max(dot(bent, normalize(to_sun + eye)), 0.0);
	float d = nh * nh * (a2 - 1.0) + 1.0;
	sun_out = sun + lean * a2 * 0.01 / (d * d);
	lamp_paint = mix(body, snow_colour, snow);
	// The snow around, lit by the sun, lights what looks down or sideways. It takes the place of the
	// constant glow of today, and goes out with the sun.
	IRRADIANCE = vec4(sky_light * sky + snow_light * lamp_paint * (0.5 - 0.5 * normal.y), 1.0);
	ROUGHNESS = rough;
	SPECULAR = 0.5;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * sun_out * (1.0 / PI);
	} else {
		// A lamp only paints and glints: the path of the light was baked for the sun.
		// Its light creeps round the corner by a third (wrap of light_path_v2, energy kept).
		float facing = dot(NORMAL, LIGHT);
		vec3 arrives = LIGHT_COLOR * ATTENUATION;
		DIFFUSE_LIGHT += arrives * lamp_paint * (max(facing + 0.35, 0.0) * 0.5487 / PI);
		arrives *= max(facing, 0.0);
		float a2 = ROUGHNESS * ROUGHNESS;
		a2 *= a2;
		float nh = clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0);
		float d = nh * nh * (a2 - 1.0) + 1.0;
		SPECULAR_LIGHT += arrives * (a2 * 0.0032 / (d * d));
	}
}
