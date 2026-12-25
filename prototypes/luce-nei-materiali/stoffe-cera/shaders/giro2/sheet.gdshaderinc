// PROTOTYPE - NOT FOR PRODUCTION
// Light through one sheet of cloth or paper, round two. For a spatial shader without its own
// light(). In vertex(): sheet_vertex_* below. At the end of fragment() write sheet_front,
// sheet_through, sheet_gap, sheet_lamp, sheet_lamp_front, sheet_rib and LIGHT_VERTEX.
//
// Only the matter decides: from the painted colour of ONE sheet come the light it sends back (R)
// and the light it lets through (T), with R + T <= 1. More layers, hems and folds change the
// thickness; the lamp is a point at a real place, so what is near it is brighter.
#include "res://comune/light_path_v2.gdshaderinc"

// Direction to the sun (or the moon) in world space, written by DayNightCycle.
global uniform vec4 sun_glint;
// Scattering times thickness of one layer: 0.8 rice paper, 1.6 linen, 2.4 tent canvas.
uniform float layer_thickness : hint_range(0.1, 6.0) = 1.6;
// Light that crosses on the skin of the fibres and meets the dye once instead of many times: paler
// than what goes through the threads. It keeps a red sail from looking like a red lamp.
uniform float loose_light : hint_range(0.0, 0.2) = 0.05;
// Share of the crossing light that a thin sheet only bends a little: one sees a soft hot spot where
// the source is, and it moves with the eye. The rest comes out evenly all around.
uniform float forward_share : hint_range(0.0, 1.0) = 0.25;
// How much brighter than its paint the front may be, if the energy left allows it.
uniform float front_gain : hint_range(1.0, 1.4) = 1.0;
// Folds and yarns smaller than the mesh: spread of their slope. They catch light that runs along
// the cloth, on both faces. Not a wrap: the light is the same, seen on a rougher surface.
uniform float small_folds : hint_range(0.0, 0.6) = 0.08;
// Straight holes between the threads, seen face on.
uniform float gap_share : hint_range(0.0, 0.3) = 0.012;
// Sunlight the ground sends back on what hangs over it (its colour): both faces take it.
uniform vec3 ground_colour : source_color = vec3(0.50, 0.54, 0.35);
// Lamp closed inside the sheet, in the space of the MESH (metres), and radius of the room
// (0: no lamp). In mesh space it is right for every copy of a MultiMesh.
instance uniform vec4 lamp_inside : instance_index(10) = vec4(0.0);
// Share of the walls that throws the light back (openings and ground do not).
uniform float room_closed : hint_range(0.0, 1.0) = 0.7;
// omni_attenuation of that lamp, and share of its strength the sheet receives: the lamps of the
// game light a street, a flame would not.
uniform float lamp_decay = 1.0;
uniform float lamp_share : hint_range(0.0, 1.0) = 0.5;

// Lamp in view space, w = radius of the room in metres of the world (0: no lamp).
varying flat vec4 lamp_seen;
varying vec3 sheet_front;
varying vec3 sheet_through;
varying float sheet_gap;
// Direction to the lamp inside and what turns its ATTENUATION into the light of a point source.
varying vec4 sheet_lamp;
// Shadow of the rods on the light of the lamp, and on the light of the other walls.
varying vec2 sheet_rib;

const float BEAM_SHARPNESS = 40.0;
// Some 25 degrees of spread.
const float FORWARD_SHARPNESS = 11.0;

vec4 sheet_lamp_to_view(vec4 inside, mat4 view_matrix, mat4 model_matrix) {
	vec3 at = (view_matrix * (model_matrix * vec4(inside.xyz, 1.0))).xyz;
	return vec4(at, inside.w * length(model_matrix[0].xyz));
}

// A beam that falls askew scatters nearer to the lit side and less of it gets across (escape
// function, mean 1 over the hemisphere). This is what draws the folds.
float sheet_slant(float facing) {
	return 0.5 + 0.75 * facing;
}

// Light through `layers` sheets when `seen` is the colour of ONE of them in front light, which is
// what the textures of the game hold. The loose light is added, then the whole is held under what
// `seen` leaves, with one factor for the three channels: the limit must not change the hue.
vec3 sheet_cross(vec3 seen, float sx, float layers, float loose) {
	vec3 r = clamp(seen, vec3(0.005), vec3(0.95));
	vec3 x = 0.5 * (1.0 / r - r) * sx;
	vec3 thin = 2.2 / ((x * x + vec3(2.2)) * sx * sx);
	vec3 a = max(0.5 * (1.0 / r + r - r * thin), vec3(1.0005));
	vec3 b = sqrt(a * a - vec3(1.0));
	vec3 through = lp_layer(a - b, b * sx * layers);
	vec3 once = sqrt(r / max(r.r, max(r.g, r.b)));
	through += (vec3(1.0) - through) * once * loose * exp(1.0 - layers);
	vec3 room = (vec3(1.0) - r) / (1.25 * through);
	return through * min(1.0, min(room.r, min(room.g, room.b)));
}

// What the front sends back: the painted colour, up to front_gain times brighter (the light of the
// game is exposed for it) as long as the sum stays under one.
vec3 sheet_kept(vec3 seen, vec3 through, float gain) {
	vec3 r = clamp(seen, vec3(0.005), vec3(0.95));
	vec3 room = (vec3(1.0) - 1.25 * through) / r;
	return r * clamp(min(room.r, min(room.g, room.b)), 1.0, gain);
}

// Straight light through the holes: they close as the sheet turns, the threads being thick.
float sheet_hole(float share, float layers, float facing) {
	return pow(share, layers / max(facing, 0.05));
}

// View-space point where the shadows are looked up: `reach` metres toward the sun on a sheet lit
// from behind, past its own layers, which count as thickness. With a lamp inside, or by the lit
// side, it does not move: the other lamps are measured from the same point.
vec3 sheet_shadow_point(vec3 vertex, vec3 normal, float reach, mat4 view_matrix, vec4 lamp) {
	if (lamp.w > 0.0) {
		vec3 way = lamp.xyz - vertex;
		return vertex + normalize(way) * 0.04 * step(dot(normal, way), 0.0);
	}
	vec3 to_sun = mat3(view_matrix) * sun_glint.xyz;
	return vertex + to_sun * reach * smoothstep(0.0, 0.12, -dot(normal, to_sun));
}

// xyz: way to the lamp from the point where the shadows are read. w: ATTENUATION times this is a
// flame that falls with the square of the distance, as strong as the lamp at the radius of the room.
vec4 sheet_lamp_light(vec3 vertex, vec3 light_vertex, vec4 lamp, float decay) {
	vec3 way = lamp.xyz - light_vertex;
	float read = length(way);
	float far = max(distance(lamp.xyz, vertex), 0.15 * lamp.w);
	return vec4(way / read, pow(read, decay) * pow(lamp.w, 2.0 - decay) / (far * far));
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

// Light of a source at `toward` seen through a sheet by `eye`, against the same light spread evenly.
// Both parts carry the same energy: the lobe is worth one over the sphere.
float sheet_spread(vec3 eye, vec3 toward, float share) {
	float lobe = 0.5 * FORWARD_SHARPNESS * exp(FORWARD_SHARPNESS * (dot(eye, -toward) - 1.0));
	return 1.0 + share * (lobe - 1.0);
}

// Mean of max(cos, 0) over a surface whose slope varies by `spread`, divided by its own mean over
// all directions, so that rough and smooth cloth receive the same light.
float sheet_facing(float facing, float spread) {
	float w2 = spread * spread + 1e-4;
	return 0.5 * (facing + sqrt(facing * facing + w2)) / (1.0 + w2 * (1.193 - 0.5 * log(w2)));
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float front = sheet_facing(facing, small_folds);
	float behind = sheet_facing(-facing, small_folds);
	vec3 power = LIGHT_COLOR / LP_PI;
	float across = behind * sheet_slant(behind) * sheet_spread(VIEW, LIGHT, forward_share);
	bool closed = !LIGHT_IS_DIRECTIONAL && lamp_seen.w > 0.0;
	if (closed && dot(LIGHT, sheet_lamp.xyz) > 0.9995) {
		// Its own lamp: straight light, then what the walls send to each other, R + R^2 + ...
		power *= lamp_share;
		vec3 back = sheet_front * room_closed;
		vec3 walls = back / (vec3(1.0) - min(back, vec3(0.95))) * pow(lamp_seen.w, -lamp_decay);
		float lamp = ATTENUATION * sheet_lamp.w;
		vec3 seen = sheet_through * (across * lamp * sheet_rib.x + walls * sheet_rib.y);
		DIFFUSE_LIGHT += per_albedo(seen + sheet_front * front * lamp, ALBEDO) * power;
	} else if (!(closed && facing < 0.0)) {
		// The light of the next lantern would have to cross two walls: left out above.
		power *= ATTENUATION;
		float holes = sheet_hole(sheet_gap, 1.0, behind);
		vec3 seen = sheet_front * front + sheet_through * (across * (1.0 - holes));
		if (LIGHT_IS_DIRECTIONAL) {
			vec3 up = VIEW_MATRIX[1].xyz;
			float low = 0.5 - 0.5 * dot(NORMAL, up);
			vec3 ground = ground_colour * max(dot(LIGHT, up), 0.0);
			seen += ground * (sheet_front * low + sheet_through * (1.0 - low));
		}
		DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * power;
		SPECULAR_LIGHT += power * (behind * holes * 0.5 * BEAM_SHARPNESS
				* exp(BEAM_SHARPNESS * (dot(VIEW, -LIGHT) - 1.0)));
	}
}
