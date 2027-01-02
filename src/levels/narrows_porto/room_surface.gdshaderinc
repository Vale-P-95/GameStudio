#include "res://src/levels/narrows_porto/room_openings.gdshaderinc"

#ifdef PHOTO
uniform int photo = 0;
// Who the shine is for: somebody outside, even in the pictures taken inside.
uniform vec3 onlooker;
#endif
uniform sampler2DArray layers : filter_nearest, repeat_disable, hint_default_black;
uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float normal_depth = 1.0;
uniform float roughness = 1.0;
uniform float metallic = 0.0;
uniform float repeats = 1.0;
uniform bool turned = false;
uniform bool painted = false;
uniform vec3 gain = vec3(1.0);
// How much of the texture seen again, FINER times smaller, is laid over it up close.
uniform float fine = 0.0;
const float FINER = 4.3;
// The wood under the flaking paint: grey with salt, not fresh.
const vec3 BARE = vec3(0.74, 0.84, 0.98);
uniform vec3 through : source_color = vec3(0.0);
// Water: metres a second its ripples run along the unwrapping; zero for everything else.
uniform float flow = 0.0;
// How much of the sun the sea throws up on what looks down at it, close to the openings.
uniform float sea_glints = 0.0;

// Written every frame by LitRoom: colour and strength of each light.
uniform vec3 room_sky;
uniform vec3 room_fire;
uniform vec3 room_sun;
// The two layers of the sun around this hour, and how far between them.
uniform vec3 room_hour;
// How much water lies on the floor of the room, and up to what height the floor goes.
uniform float wet = 0.0;
uniform float wet_below = 0.0;
// Her feet: the ground under her takes less of the light of the room.
uniform vec3 wren_at = vec3(0.0, -1000.0, 0.0);
// Balls that stand for her: height of the middle and radius (m).
const int BALLS = 4;
const vec2 BALL[BALLS] = {vec2(0.10, 0.17), vec2(0.45, 0.15), vec2(0.90, 0.20), vec2(1.35, 0.22)};
// The bounced light is raised to be seen (LitRoom): where the open sky itself falls, on sills and
// jambs, it needs no raising, or they glow at night.
const float FULL_SKY = 4.6;

varying vec3 lit_sky;
varying vec3 lit_sun;
varying vec3 lit_fire;
varying vec3 from_window;

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	ivec3 size = textureSize(layers, 0);
	ivec2 texel = ivec2(floor(UV2 * vec2(size.xy)));
	lit_sky = texelFetch(layers, ivec3(texel, 0), 0).rgb;
	lit_sky /= 1.0 + FULL_SKY * dot(lit_sky, vec3(0.333));
	lit_fire = texelFetch(layers, ivec3(texel, 1), 0).rgb;
	// Right over the flames the light is far beyond what a picture can hold.
	lit_fire /= 1.0 + 3.5 * dot(lit_fire, vec3(0.333));
	lit_sun = mix(
		texelFetch(layers, ivec3(texel, 2 + int(room_hour.x)), 0).rgb,
		texelFetch(layers, ivec3(texel, 2 + int(room_hour.y)), 0).rgb,
		room_hour.z);
	// Where most of the sky comes from: each opening counts by its size, distance and slant.
	vec3 sum = vec3(0.0, 0.0001, 0.0);
	for (int i = 0; i < OPENINGS; i++) {
		vec3 way = opening_at[i] - world_at;
		float far = max(length(way), 0.3);
		sum += way / far * abs(way.z) / far * opening_half[i].x * opening_half[i].y / (far * far);
	}
	from_window = normalize(sum);
}

// The light worked out for the smooth face, seen by the bumps of the material: brighter where they
// turn to the light, darker where they turn away.
float relief(vec3 bumped, vec3 smooth_face, vec3 way, float sharp) {
	float flat_light = max(dot(smooth_face, way), 0.0) * 0.75 + 0.25;
	float bump_light = max(dot(bumped, way), 0.0) * 0.75 + 0.25;
	return mix(1.0, clamp(bump_light / flat_light, 0.35, 1.9), sharp);
}

// How much of the light of the room is left beside Wren: each ball hides what it covers of the sky
// over the surface.
float beside_wren(vec3 smooth_face) {
	float left = 1.0;
	for (int i = 0; i < BALLS; i++) {
		vec3 way = wren_at + vec3(0.0, BALL[i].x, 0.0) - world_at;
		float far = max(length(way), BALL[i].y);
		float seen = clamp(dot(smooth_face, way / far) + 0.15, 0.0, 1.0);
		left *= 1.0 - min(1.15 * seen * BALL[i].y * BALL[i].y / (far * far), 0.7);
	}
	return left;
}

// Ripples of running water: three trains that never fall in step.
vec2 ripples(vec2 at) {
	at.y -= TIME * flow;
	vec2 slope = vec2(0.0);
	slope += vec2(0.35, 1.0) * cos(dot(at, vec2(11.0, 31.0)) + 1.7 * sin(at.x * 23.0 + TIME));
	slope += vec2(-0.8, 0.6) * cos(dot(at, vec2(-43.0, 37.0)) + 2.3 * TIME);
	slope += vec2(0.9, 0.45) * 0.7 * cos(dot(at, vec2(83.0, 47.0)) - 3.1 * TIME);
	return slope * 0.10;
}

// The net of light that waves throw on a vault: bright threads where the bent rays cross.
float net_of_light(vec2 at) {
	vec2 bent = at * 2.1;
	float sum = 0.0;
	for (int i = 1; i <= 3; i++) {
		float n = float(i);
		float turn = TIME * 0.55 * (1.0 - 0.27 * n);
		bent = at * 2.1 + vec2(cos(turn - bent.x) + sin(turn + bent.y), sin(turn - bent.y) + cos(turn + bent.x));
		vec2 thread = vec2(sin(bent.x + turn), cos(bent.y + turn));
		sum += 0.035 / max(length(thread * 0.5), 0.05);
	}
	return clamp(pow(sum * 0.72, 3.0), 0.0, 1.4);
}

// Water left on a floor that is washed all day: wide patches with a torn edge, deeper where the
// stone is low, which its texture shows darker.
float puddles(vec2 at, float height) {
	float wide = sin(at.x * 1.3 + 1.7 * sin(at.y * 0.9)) + sin(at.y * 1.9 + 1.3 * sin(at.x * 1.1 + 2.0));
	float low = textureLod(albedo_map, at * 0.5, 4.0).g - height;
	return smoothstep(-0.95, 0.30, wide * 0.5 + low * 2.4);
}

void fragment() {
	vec2 at = (turned ? UV.yx : UV) * repeats;
	vec3 map = texture(albedo_map, at).rgb;
	vec3 orm = texture(orm_map, at).rgb;
	vec3 tap = texture(normal_map, at).xyz * 2.0 - 1.0;
	tap.xy = turned ? -tap.yx : tap.xy;
	if (fine > 0.0) {
		vec3 close = texture(albedo_map, at * FINER).rgb;
		vec3 even = textureLod(albedo_map, at * FINER, 9.0).rgb;
		map *= mix(1.0, clamp(dot(close, vec3(0.333)) / dot(even, vec3(0.333)), 0.4, 1.7), fine);
		vec2 bump = texture(normal_map, at * FINER).xy * 2.0 - 1.0;
		tap.xy += (turned ? -bump.yx : bump) * fine;
	}
	if (flow > 0.0) {
		tap.xy = ripples(UV);
	}
	if (metallic > 0.0) {
		// Forged iron is lifted a lot from a dark map: its rust would come out as red paint.
		map = mix(textureLod(albedo_map, at, 9.0).rgb, map, 0.3);
	}
	tap.z = sqrt(max(0.0, 1.0 - dot(tap.xy, tap.xy)));
	float dry = COLOR.a;
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	if (wet > 0.0 && up > 0.5 && world_at.y < wet_below) {
		dry *= 1.0 - wet * smoothstep(0.5, 0.95, up) * puddles(world_at.xz, dot(map, vec3(0.333)));
		map *= mix(0.62, 1.0, dry);
	}
	vec3 paint = min(map * mix(BARE, COLOR.rgb * gain, painted ? orm.b : 1.0), vec3(0.92));
	ALBEDO = paint * straight_light();
	NORMAL_MAP = tap * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = normal_depth * mix(0.25, 1.0, dry);
	ROUGHNESS = mix(0.10, clamp(orm.g * roughness, 0.05, 1.0), dry);
	float metal = metallic * orm.b;
	METALLIC = metal;
	// Soot drinks the light: it does not shine even at a slant.
	float clean = smoothstep(0.01, 0.06, dot(paint, vec3(0.333)));
	SPECULAR = 0.5 * clean;
	METALLIC *= clean;

	vec3 smooth_face = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 bumped = normalize(mix(NORMAL, TANGENT * tap.x + BINORMAL * tap.y + NORMAL * tap.z, NORMAL_MAP_DEPTH));
	bumped = normalize((INV_VIEW_MATRIX * vec4(bumped, 0.0)).xyz);
	vec3 to_heart = normalize(room_heart - world_at);
	vec3 gathered = lit_sky * room_sky * relief(bumped, smooth_face, from_window, 0.75);
	gathered += lit_sun * room_sun * relief(bumped, smooth_face, vec3(0.0, -0.45, 0.89), 0.35);
	gathered += lit_fire * room_fire * relief(bumped, smooth_face, to_heart, 0.45);

	if (sea_glints > 0.0) {
		// Low rays come in under the arches and climb: more on the vaults, less the deeper they go.
		float deep = opening_at[0].z - world_at.z;
		float looks_down = smoothstep(0.1, 0.8, -smooth_face.y) + 0.35 * smoothstep(0.3, 0.9, smooth_face.z);
		float reach = smoothstep(0.2, 1.4, deep) * smoothstep(6.5, 1.8, deep);
		gathered += room_sun * sea_glints * looks_down * reach * net_of_light(world_at.xz + world_at.y * 0.6);
	}

	gathered *= beside_wren(smooth_face);

	vec3 view = normalize(world_at - CAMERA_POSITION_WORLD);
	float facing = max(dot(-view, bumped), 0.0);
	vec3 shine = mix(vec3(0.04), paint, metal);
	shine += (max(vec3(1.0 - ROUGHNESS), shine) - shine) * pow(1.0 - facing, 5.0);
	shine *= clean;
	float window = mirrored_openings(reflect(view, bumped), ROUGHNESS);
	// Where no sky arrives something stands in between: no window is mirrored there.
	window *= smoothstep(0.02, 0.09, dot(lit_sky, vec3(0.333)));
	// What the surface does not see of the openings it sees of the room: about as bright as here.
	vec3 mirrored = window * room_sky * WINDOW + gathered * (1.0 - window) * 0.6;
	EMISSION = paint * (1.0 - metal) * gathered * orm.r + mirrored * shine * orm.r;
	AO = orm.r;
	AO_LIGHT_AFFECT = 0.3;
#ifdef CLOTH
	BACKLIGHT = through;
#endif
#ifdef PHOTO
	// What photo_rooms.gd asks for, instead of the picture.
	// The paint, then the three lights as they fall on it, then how far it is and how much of
	// the openings it mirrors.
	vec3 look = normalize(world_at - onlooker);
	float gloss = max(1.0 - ROUGHNESS, 0.04) - 0.04;
	gloss = (0.04 + gloss * pow(1.0 - max(dot(-look, bumped), 0.0), 5.0)) * clean;
	gloss *= mirrored_openings(reflect(look, bumped), ROUGHNESS) * smoothstep(0.02, 0.09, dot(lit_sky, vec3(0.333)));
	vec3 asked[6] = {paint * orm.r, lit_sky, lit_fire, lit_sun, vec3(distance(world_at, CAMERA_POSITION_WORLD)), vec3(gloss * orm.r)};
	ALBEDO = asked[photo];
#endif
}
