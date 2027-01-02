shader_type spatial;
// A room seen from afar: its pictures (RoomPhoto) laid on the light shape that throws its shadows.
// The shape gives the depth, so nothing slides when the eye walks by, and the light is worked out
// here like in room_surface, from the same values: it follows the hour and the flames.
render_mode ambient_light_disabled, diffuse_burley, specular_schlick_ggx, cull_back;

#include "res://src/levels/narrows_porto/room_openings.gdshaderinc"

uniform sampler2DArray paint_map : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray light_map : filter_linear, repeat_disable, hint_default_black;
uniform vec3 room_sky;
uniform vec3 room_fire;
uniform vec3 room_sun;
uniform vec3 room_hour;
// Where the pictures of the front were taken (world), and RoomPhoto.lens() of each.
const int MAX_FRONTS = 3;
uniform vec3 fronts[MAX_FRONTS];
uniform vec3 front_lenses[MAX_FRONTS];
uniform int front_count = 1;
// Where the others were taken, inside.
const int MAX_EYES = 2;
uniform vec3 eyes[MAX_EYES];
uniform int eye_count = 1;
const int PICTURES = MAX_FRONTS + MAX_EYES;
// Metres in the alpha of the paint at 1.
uniform float far = 24.0;
const int LIGHTS = 9;
const float FACE_HALF = 1.02;
// A picture that saw something nearer than this (m) in front of the point did not see the point.
const float SAME = 0.15;

// Where a point falls on the face of the cube that looks at it: place on the face and its number.
vec3 on_cube(vec3 way) {
	vec3 size = abs(way);
	if (size.y >= size.x && size.y >= size.z) {
		float up = sign(way.y);
		return vec3(vec2(up * way.x, -way.z) / size.y, up > 0.0 ? 4.0 : 5.0);
	}
	if (size.x >= size.z) {
		return vec3(vec2(sign(way.x) * way.z, -way.y) / size.x, way.x > 0.0 ? 0.0 : 1.0);
	}
	return vec3(vec2(-sign(way.z) * way.x, -way.y) / size.z, way.z > 0.0 ? 2.0 : 3.0);
}

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Place, half width (m) of the picture and how well it shows the surface here, for the picture of
// the front number `i`, or for the face of the cube of an eye after them. `facing` is zero for the
// pictures that cannot have seen it.
void look(int i, vec3 smooth_face, out vec3 there, out float wide, out float facing) {
	vec3 way = world_at - (i < front_count ? fronts[i] : eyes[i - front_count]);
	if (i < front_count) {
		vec3 lens = front_lenses[i];
		vec2 place = (way.xy / -way.z - lens.xy) / lens.z;
		there = vec3(vec2(place.x, -place.y) * 0.5 + 0.5, float(i));
		wide = -way.z * lens.z;
		facing = all(lessThan(abs(place), vec2(1.0))) ? 1.0 : 0.0;
	} else {
		vec3 face = on_cube(way);
		there = vec3(face.xy / FACE_HALF * 0.5 + 0.5, float(front_count + (i - front_count) * 6) + face.z);
		wide = max(abs(way.x), max(abs(way.y), abs(way.z))) * FACE_HALF;
		facing = 1.0;
	}
	facing *= max(-dot(smooth_face, normalize(way)), 0.0) / wide;
}

void fragment() {
	// The shape has no normals of its own.
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	vec3 smooth_face = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float side = float(textureSize(paint_map, 0).x);
	// Width (m) of a pixel of the screen here.
	float pixel = length(fwidth(world_at)) * 0.7;
	vec3 there[PICTURES];
	float wide[PICTURES];
	float facing[PICTURES];
	int count = front_count + eye_count;
	for (int i = 0; i < count; i++) {
		look(i, smooth_face, there[i], wide[i], facing[i]);
	}
	vec3 at = there[0];
	vec4 seen = vec4(0.0);
	float gap = 1000.0;
	// From the one that shows it best, until one has seen this very point and nothing before it.
	for (int turn = 0; turn < count && gap > SAME; turn++) {
		int best = 0;
		for (int i = 1; i < count; i++) {
			best = facing[i] > facing[best] ? i : best;
		}
		if (facing[best] < 0.0) {
			break;
		}
		facing[best] = -1.0;
		vec4 other = textureLod(paint_map, there[best], log2(max(pixel * side / (wide[best] * 2.0), 1.0)));
		vec3 from = best < front_count ? fronts[best] : eyes[best - front_count];
		float miss = abs(other.a * far - distance(world_at, from));
		if (miss < gap) {
			gap = miss;
			seen = other;
			at = there[best];
		}
	}
	float layer = at.z * float(LIGHTS);
	vec3 sky = textureLod(light_map, vec3(at.xy, layer), 0.0).rgb;
	vec3 gathered = sky * room_sky;
	gathered += textureLod(light_map, vec3(at.xy, layer + 1.0), 0.0).rgb * room_fire;
	gathered += mix(
		textureLod(light_map, vec3(at.xy, layer + 2.0 + room_hour.x), 0.0).rgb,
		textureLod(light_map, vec3(at.xy, layer + 2.0 + room_hour.y), 0.0).rgb,
		room_hour.z) * room_sun;
	ALBEDO = seen.rgb * straight_light();
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	float mirrored = textureLod(light_map, vec3(at.xy, layer + 8.0), 0.0).r;
	EMISSION = seen.rgb * gathered + gathered * 0.024 + mirrored * WINDOW * room_sky;
}
