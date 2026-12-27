// PROTOTYPE - NOT FOR PRODUCTION
// Light through one sheet of cloth or paper. Include it in a spatial shader that has no light()
// of its own; at the end of fragment() write sheet_layers, sheet_through, sheet_front (a varying can
// only be written there), LIGHT_VERTEX = sheet_shadow_point(...) and sheet_lamp_way.
//
// Kubelka-Munk gives the light the threads let through from the painted colour alone: a stack of n
// equal sheets is one sheet n times thicker (the law composes exactly, T1T2/(1-R1R2) included), so
// hems, seams and garments of two layers only change the thickness.
#include "res://comune/light_path.gdshaderinc"

// Direction to the sun (or the moon) in world space, written by DayNightCycle.
global uniform vec4 sun_glint;
// Scattering times thickness of one layer: 0.8 rice paper, 1.4 linen, 2.0 tent canvas.
uniform float layer_thickness : hint_range(0.1, 6.0) = 1.4;
// Share of holes between the threads, seen face on.
uniform float gap_share : hint_range(0.0, 0.3) = 0.02;
// How far toward the light the shadow is looked up on a sheet lit from behind (m): past the
// second layer of the same garment, which is counted as thickness and must not count twice.
uniform float own_layers_reach : hint_range(0.0, 0.5) = 0.18;
// Lamp closed inside the sheet: place in the world and radius of the room it lights (0: none).
instance uniform vec4 lamp_inside = vec4(0.0);
// Share of the inner walls that throws the light back (the ground and the openings do not).
uniform float lamp_room_closed : hint_range(0.0, 1.0) = 0.7;
// Attenuation exponent of that OmniLight3D, and share of its strength the sheet receives: the
// lamps of the game are stronger than a real flame, because they have to light a street.
uniform float lamp_decay = 1.0;
uniform float lamp_share : hint_range(0.0, 1.0) = 1.0;

varying vec3 sheet_front;
varying vec3 sheet_through;
varying float sheet_layers;
// Direction to the lamp inside, from the point where the shadows are looked up.
varying vec3 sheet_lamp_way;

// R: handmade paper, G: linen (tools/make_thickness.py). Thickness around one half; the mipmaps
// average it with distance, so it can not shimmer.
uniform sampler2D thickness_map : filter_linear_mipmap_anisotropic, repeat_enable;

const float FRONT_WRAP = 0.25;
// Brings the lit side to the brightness the cloth of the game has under a high sun.
const float FRONT_GAIN = 1.2;
// Sharpness of the light that crosses the holes: threads bend it by some ten degrees.
const float BEAM_SHARPNESS = 40.0;

// Holes close as the sheet turns: the threads have a thickness of their own.
float sheet_gaps(float face_on, float layers, float facing) {
	return pow(face_on, layers / max(facing, 0.05));
}

// A beam that falls askew scatters nearer to the lit side, so less of it gets across (diffusion
// escape function, mean 1 over the hemisphere). This is what draws the folds.
float sheet_slant(float facing) {
	return 0.5 + 0.75 * facing;
}

// What the front keeps: the painted colour, but never more than what did not cross, over the
// hemisphere (first limit) and face on (second one). One factor for the three channels: the limit
// must not change the hue.
vec3 sheet_kept(vec3 paint, vec3 through) {
	vec3 room = min(vec3(1.0) - through, vec3(1.25) - 1.5625 * through) / paint;
	return paint * min(FRONT_GAIN, min(room.r, min(room.g, room.b)));
}

// View-space point where the shadows are looked up.
vec3 sheet_shadow_point(vec3 vertex, vec3 normal, mat4 view_matrix) {
	if (lamp_inside.w > 0.0) {
		vec3 to_lamp = (view_matrix * vec4(lamp_inside.xyz, 1.0)).xyz - vertex;
		if (dot(normal, to_lamp) < 0.0) {
			return vertex + normalize(to_lamp) * 0.05;
		}
	}
	vec3 to_sun = mat3(view_matrix) * sun_glint.xyz;
	return vertex + to_sun * own_layers_reach * smoothstep(0.0, 0.12, -dot(normal, to_sun));
}

vec3 sheet_to_lamp(vec3 light_vertex, mat4 view_matrix) {
	return normalize((view_matrix * vec4(lamp_inside.xyz, 1.0)).xyz - light_vertex);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float behind = max(-facing, 0.0);
	float gaps = sheet_gaps(gap_share, sheet_layers, behind);
	float front = max((facing + FRONT_WRAP) / ((1.0 + FRONT_WRAP) * (1.0 + FRONT_WRAP)), 0.0);
	vec3 seen = sheet_front * front;
	seen += sheet_through * (behind * sheet_slant(behind) * (1.0 - gaps));
	bool lamp_behind = !LIGHT_IS_DIRECTIONAL && lamp_inside.w > 0.0 && facing < 0.0;
	// Its own lamp, not the one of the next lantern, whose light would have to cross two walls.
	bool from_inside = lamp_behind && dot(LIGHT, sheet_lamp_way) > 0.9995;
	vec3 power = LIGHT_COLOR * (from_inside ? lamp_share / PI : 1.0 / PI);
	vec3 light_here = lamp_behind && !from_inside ? vec3(0.0) : power * ATTENUATION;
	DIFFUSE_LIGHT += per_albedo(seen, ALBEDO) * light_here;
	// Straight light through the holes: it keeps the colour of the sun and goes on the way it
	// came, so it is there only where one looks almost into the sun.
	float ahead = dot(VIEW, -LIGHT);
	SPECULAR_LIGHT += light_here * (behind * gaps * 0.5 * BEAM_SHARPNESS
			* exp(BEAM_SHARPNESS * (ahead - 1.0)));
	// A lamp in a closed room of cloth: what the walls throw back to each other reaches even the
	// places in shadow. Mean light on the walls times the geometric series of the bounces.
	if (from_inside) {
		vec3 back = sheet_front * lamp_room_closed;
		vec3 room = back / (vec3(1.0) - back) * pow(lamp_inside.w, -lamp_decay);
		DIFFUSE_LIGHT += per_albedo(sheet_through * room, ALBEDO) * power;
	}
}
