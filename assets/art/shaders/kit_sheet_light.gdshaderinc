// Light through one sheet of cloth, hide or paper (LightInCloth). For a spatial shader without its
// own light(). In vertex() write sheet_lamp_at; at the end of fragment() write every other varying
// below and LIGHT_VERTEX.
//
// Only the matter decides. From the painted colour of ONE sheet come the light it sends back (R)
// and the light it lets through (T), with R + T never over 1. Hems, patches and folds are more
// layers, so they grow darker and deeper in colour by themselves. The lamp is a point at a real
// place, so the cloth near it is brighter.
//
// The layer is the two-stream (Kubelka-Munk) solution with one exponential. The same formula in
// GDScript is KitSheets.crossing(); test_light_in_cloth.gd holds the two together.

// Direction to the sun (or the moon) in world space and its strength, written by DayNightCycle.
global uniform vec4 sun_glint;
// Scattering times thickness of one layer: 0.9 rice paper, 1.6 linen, 1.8 tent canvas.
uniform float layer_thickness : hint_range(0.1, 6.0) = 1.6;
// Light that crosses on the skin of the fibres and meets the dye once instead of many times: paler
// than what goes through the threads. It keeps a red sail from looking like a red lamp.
uniform float loose_light : hint_range(0.0, 0.2) = 0.05;
// Share of the crossing light that a thin sheet only bends a little: a soft hot spot where the
// source is, that moves with the eye. The rest comes out evenly all around.
uniform float forward_share : hint_range(0.0, 1.0) = 0.25;
// How much brighter than its paint the front may be, if the energy left allows it.
uniform float front_gain : hint_range(1.0, 1.4) = 1.0;
// Folds and yarns smaller than the mesh: spread of their slope. They catch light that runs along
// the cloth, on both faces. Not a wrap: the light is the same, seen on a rougher surface.
uniform float small_folds : hint_range(0.0, 0.6) = 0.08;
// Straight holes between the threads, seen face on.
uniform float gap_share : hint_range(0.0, 0.3) = 0.0;
// Sunlight the ground sends back on what hangs over it (its colour): both faces take it.
uniform vec3 ground_colour : source_color = vec3(0.50, 0.54, 0.35);
// Lamp closed inside the sheet, in the space of the MESH (metres), so that it is right for every
// copy, however turned and scaled. w: radius of the room; 0 no lamp; negative: only the copies of
// a MultiMesh whose custom data says so (KitSheets.nest) have it lit. Slot 11 is kept free for a
// burning wick.
instance uniform vec4 lamp_inside : instance_index(10) = vec4(0.0);
// Share of the walls that throws the light back (openings and ground do not).
uniform float room_closed : hint_range(0.0, 1.0) = 0.6;
// Share of the lamp that the sheet receives: the lamps of the game light a street, a flame would
// not.
uniform float lamp_share : hint_range(0.0, 2.0) = 0.5;
// The lamp node already has the colour it takes by crossing the sheet, since that is what reaches
// the place around; the sheet itself is lit by the naked flame. Written by KitSheets.
uniform vec3 lamp_filter = vec3(1.0);

// Lamp in view space, w = radius of the room in metres of the world (0: no lamp).
varying flat vec4 sheet_lamp_at;
varying vec3 sheet_front;
varying vec3 sheet_through;
varying float sheet_gap;
varying vec3 sheet_ground;
// Way to the lamp inside and what turns its ATTENUATION into the light of a point source.
varying vec4 sheet_lamp;
// Shadow of the ribs on the light of the lamp, and on the light of the other walls.
varying vec2 sheet_rib;

const float SHEET_PI = 3.14159265359;
// A beam that crosses askew is 1.25 times its mean at most (sheet_slant): the room left for it.
const float SHEET_MOST = 1.25;
const vec2 SHEET_PAINT = vec2(0.005, 0.95);
const float BEAM_SHARPNESS = 40.0;
// Some 25 degrees of spread.
const float FORWARD_SHARPNESS = 11.0;
// Cosine within which a light is taken for the lamp inside.
const float OWN_LAMP = 0.9998;

// What the baked COLOR.a says: metres to the hem (steps of 4 mm) and other layers behind
// (quarters). A full byte is a mesh without that data: one layer, no hem.
vec2 sheet_decode(float alpha) {
	float code = floor(alpha * 255.0 + 0.5);
	return code > 254.5 ? vec2(0.06, 0.0) : vec2(floor(code / 16.0) * 0.004, mod(code, 16.0) * 0.25);
}

vec4 sheet_lamp_to_view(float lit_copy, mat4 view_matrix, mat4 model_matrix) {
	float room = lamp_inside.w < 0.0 ? -lamp_inside.w * step(0.5, lit_copy) : lamp_inside.w;
	vec3 at = (view_matrix * (model_matrix * vec4(lamp_inside.xyz, 1.0))).xyz;
	return vec4(at, room * length(model_matrix[0].xyz));
}

// Light through `layers` sheets when `seen` is the colour of ONE of them in front light, which is
// what the textures of the game hold. The loose light is added, then the whole is held under what
// `seen` leaves, with one factor for the three channels: the limit must not change the hue.
vec3 sheet_cross(vec3 seen, float layers) {
	float sx = layer_thickness;
	vec3 r = clamp(seen, SHEET_PAINT.x, SHEET_PAINT.y);
	vec3 x = 0.5 * (1.0 / r - r) * sx;
	vec3 thin = 2.2 / ((x * x + 2.2) * sx * sx);
	vec3 a = max(0.5 * (1.0 / r + r - r * thin), vec3(1.0005));
	vec3 b = sqrt(a * a - 1.0);
	vec3 pile = a - b;
	vec3 e = exp(-b * sx * layers);
	vec3 p2 = pile * pile;
	vec3 through = (1.0 - p2) * e / (1.0 - p2 * e * e);
	vec3 once = sqrt(r / max(r.r, max(r.g, r.b)));
	through += (1.0 - through) * once * loose_light * exp(1.0 - layers);
	vec3 room = (1.0 - r) / (SHEET_MOST * through);
	return through * min(1.0, min(room.r, min(room.g, room.b)));
}

// What the front sends back: the painted colour, up to front_gain times brighter (the light of the
// game is exposed for it) as long as the sum stays under one.
vec3 sheet_kept(vec3 seen, vec3 through) {
	vec3 r = clamp(seen, SHEET_PAINT.x, SHEET_PAINT.y);
	vec3 room = (1.0 - SHEET_MOST * through) / r;
	return r * clamp(min(room.r, min(room.g, room.b)), 1.0, front_gain);
}

// Light left by the straight holes of `layers` sheets.
float sheet_gaps(float layers) {
	return gap_share > 0.0 ? pow(gap_share, layers) : 0.0;
}

// View-space point where the shadows are looked up: `reach` metres towards the sun, past the sheet
// itself, whose layers already count as thickness, and past the coarser mesh that casts its shadow.
// The engine measures every lamp from the same point, so without sunshine it does not move.
vec3 sheet_shadow_point(vec3 vertex, float reach, mat4 view_matrix) {
	float day = smoothstep(0.1, 0.2, sun_glint.w) * step(sun_glint.w, 1.0);
	return vertex + mat3(view_matrix) * sun_glint.xyz * (reach * day);
}

// xyz: way to the lamp from the point where the lights are measured. w: ATTENUATION times this is
// a flame that falls with the square of the distance, as strong as the lamp at the radius of the
// room. The lamps of the game fall with the distance (omni_attenuation 1).
vec4 sheet_lamp_light(vec3 vertex, vec3 light_vertex, vec4 lamp) {
	vec3 way = lamp.xyz - light_vertex;
	float read = max(length(way), 1e-4);
	float far = max(distance(lamp.xyz, vertex), 0.15 * lamp.w);
	return vec4(way / read, read * lamp.w / (far * far));
}

// Shadow of a rod of radius `rod` glued inside the sheet, for a point `off` metres past its
// middle. `slope` = tangent of the light along that direction: the shadow of a round rod is
// rod * sqrt(1 + slope^2) wide and slides rod * slope away, so it grows as it leaves the lamp.
// x: light of the lamp left, y: light of the other walls left.
vec2 sheet_rod(float off, float rod, float slope, float blur, float stops) {
	float reach = rod * sqrt(1.0 + slope * slope);
	float lamp = smoothstep(reach - blur, reach + blur, abs(off - rod * slope));
	float walls = smoothstep(rod - blur, rod * 2.0 + blur, abs(off));
	return vec2(1.0 - stops * (1.0 - lamp), 1.0 - 0.6 * stops * (1.0 - walls));
}

// A beam that falls askew scatters nearer to the lit side and less of it gets across (mean 1 over
// the hemisphere). This is what draws the folds.
float sheet_slant(float facing) {
	return 0.5 + 0.75 * facing;
}

// Light of a source at `toward` seen through a sheet by `eye`, against the same light spread
// evenly. Both parts carry the same energy: the lobe is worth one over the sphere.
float sheet_spread(vec3 eye, vec3 toward) {
	float lobe = 0.5 * FORWARD_SHARPNESS * exp(FORWARD_SHARPNESS * (dot(eye, -toward) - 1.0));
	return 1.0 + forward_share * (lobe - 1.0);
}

void light() {
	// Mean of max(cos, 0) over a surface whose slope varies by small_folds, on the two faces,
	// divided by its own mean over all directions: rough and smooth cloth get the same light.
	float facing = dot(NORMAL, LIGHT);
	float w2 = small_folds * small_folds + 1e-4;
	float bent = sqrt(facing * facing + w2);
	vec2 sides = 0.5 * vec2(bent + facing, bent - facing) / (1.0 + w2 * (1.193 - 0.5 * log(w2)));
	float front = sides.x;
	float behind = sides.y;
	vec3 power = LIGHT_COLOR / SHEET_PI;
	float across = behind * sheet_slant(min(behind, 1.0)) * sheet_spread(VIEW, LIGHT);
	bool closed = !LIGHT_IS_DIRECTIONAL && sheet_lamp_at.w > 0.0;
	vec3 seen = vec3(0.0);
	if (closed && dot(LIGHT, sheet_lamp.xyz) > OWN_LAMP) {
		// Its own lamp: straight light, then what the walls send to each other, R + R^2 + ...
		power *= lamp_share / lamp_filter;
		vec3 back = sheet_front * room_closed;
		vec3 walls = back / ((1.0 - min(back, vec3(0.95))) * sheet_lamp_at.w);
		float lamp = ATTENUATION * sheet_lamp.w;
		seen = sheet_through * (across * lamp * sheet_rib.x + walls * sheet_rib.y);
		seen += sheet_front * front * lamp;
	} else if (!(closed && facing < 0.0)) {
		// The light of the next lantern would have to cross two walls: left out above.
		power *= ATTENUATION;
		float holes = 0.0;
		if (LIGHT_IS_DIRECTIONAL) {
			// The holes close as the sheet turns, the threads being thick.
			holes = gap_share > 0.0 ? pow(sheet_gap, 1.0 / max(behind, 0.05)) : 0.0;
			float low = 0.5 - 0.5 * dot(NORMAL, VIEW_MATRIX[1].xyz);
			float high = max(dot(LIGHT, VIEW_MATRIX[1].xyz), 0.0);
			seen = sheet_ground * high * (sheet_front * low + sheet_through * (1.0 - low));
			SPECULAR_LIGHT += power * (behind * holes * 0.5 * BEAM_SHARPNESS
					* exp(BEAM_SHARPNESS * (dot(VIEW, -LIGHT) - 1.0)));
		}
		seen += sheet_front * front + sheet_through * (across * (1.0 - holes));
	}
	// The engine multiplies by ALBEDO after this; the light above has its colour already.
	DIFFUSE_LIGHT += seen * power / max(ALBEDO, vec3(0.02));
}
