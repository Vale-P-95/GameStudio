// Outdoor building kit: the atlas material of the GLB (albedo tinted by vertex colour, clean
// relief, ORM) plus a close-up grain chosen by the atlas zone the pixel reads, so wood gets
// fibres along its length, thatch gets straws and stone and plaster get a mineral grain. The
// atlas UVs already follow the fibre, so no model or second UV is needed. The grain fades out
// with distance.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/ground_foot.gdshaderinc"
#include "res://assets/art/shaders/kit_relief.gdshaderinc"
#ifdef KIT_SWAY
#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/kit_sway.gdshaderinc"
#endif

uniform sampler2D albedo_atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_atlas : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm_atlas : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D glow_atlas : source_color, hint_default_black;
uniform vec3 glow_colour : source_color = vec3(1.0);
uniform float glow_energy = 0.0;
// multiplied on the albedo: the same rock reads mossy in a forest and dusty on a plain
uniform vec3 tint : source_color = vec3(1.0);
// Colour of the bare stone of the land: only the stone strips of the atlas take it.
uniform vec3 stone_tint = vec3(1.0);
uniform sampler2D wood_grain : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wood_relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D straw_grain : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D straw_relief : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mineral_grain : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mineral_relief : filter_linear_mipmap_anisotropic, repeat_enable;
// Stone after the rain (0 dry, 1 wet): darker, and smooth enough to stretch the lamps on it.
uniform float wet : hint_range(0.0, 1.0) = 0.0;
// How far the day has dried the street (0 the wet night, 1 noon), set by WetStreet.
global uniform float street_drying;
// Timber that water runs over, such as a mill wheel (0 dry, 1 soaked).
uniform float soaked : hint_range(0.0, 1.0) = 0.0;
// Weather of a place, painted over the same atlas: rain-worn masonry (city) and rime (ice).
uniform float grime : hint_range(0.0, 1.0) = 0.0;
uniform float frost : hint_range(0.0, 1.0) = 0.0;
// How much of that snow a fire or busy hands keep off this piece.
uniform float swept : hint_range(0.0, 1.0) = 0.0;
uniform vec3 sky_in_water : source_color = vec3(0.30, 0.40, 0.72);
uniform float grain_colour : hint_range(0.0, 2.0) = 1.0;
uniform float wood_boost : hint_range(0.0, 2.0) = 1.4;
uniform float grain_depth : hint_range(0.0, 2.0) = 0.8;
// 1 when normal_atlas holds height and hollows too (see kit_relief): the atlases of the lands.
uniform float volume : hint_range(0.0, 1.0) = 0.0;
// Metres over which the parallax of the relief gives way to its slopes alone.
uniform float volume_from = 12.0;
uniform float volume_to = 20.0;
uniform float fade_from = 8.0;
uniform float fade_to = 14.0;

// which of the eight stones of a row each building starts from, so neighbours do not repeat
varying flat float stone_shift;
varying vec3 ground_at;
varying float facing_up;
varying vec3 local_at;
varying flat float foot_y;
varying float over_ground;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 part = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(
		mix(hash(cell), hash(cell + vec2(1.0, 0.0)), part.x),
		mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), part.x),
		part.y
	);
}

void vertex() {
	local_at = VERTEX;
	foot_y = MODEL_MATRIX[3].y;
#ifdef KIT_SWAY
	kit_sway(VERTEX, NORMAL, MODEL_MATRIX, TIME);
#endif
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	stone_shift = floor(hash(floor(MODEL_MATRIX[3].xz * 0.37)) * 8.0) / 8.0;
	ground_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	over_ground = foot_over(ground_at, foot_y);
	facing_up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	// The stone rows hold eight squares each: move along the row by whole squares. The lit glass
	// cell that sits between four of them stays where it is.
	vec2 at = UV;
	if (UV.y >= 0.25 && UV.y < 0.5 && any(greaterThan(abs(UV * 4096.0 - vec2(2048.0, 1536.0)), vec2(44.0)))) {
		at.x = fract(UV.x + stone_shift);
	}
	vec2 ddx = dFdx(UV);
	vec2 ddy = dFdy(UV);
	float sunlit = 1.0;
	float share = volume * (1.0 - smoothstep(volume_from, volume_to, length(VERTEX)));
	if (share > 0.0) {
		vec3 to_sun = (VIEW_MATRIX * vec4(sun_glint.xyz, 0.0)).xyz;
		at = kit_relief(normal_atlas, at, ddx, ddy, VERTEX, NORMAL, to_sun, share, sunlit);
	}
	vec3 orm = textureGrad(orm_atlas, at, ddx, ddy).rgb;
	vec3 base = textureGrad(albedo_atlas, at, ddx, ddy).rgb * COLOR.rgb * tint;
	if (UV.y >= 0.25 && UV.y < 0.5) {
		base *= stone_tint;
	}
	vec4 shape = textureGrad(normal_atlas, at, ddx, ddy);
	vec2 relief = shape.rg;
	// The hollows see less sky, and the sun leaves them first.
	float hollow = mix(1.0, shape.a, volume);
	float rough = orm.g;

	float near = 1.0 - smoothstep(fade_from, fade_to, length(VERTEX));
	if (near > 0.0) {
		// pixel of the 4096 atlas: wood strips above 1024, stone to 2048, plaster and turf to
		// 3072, then thatch on the left and the small cells on the right
		vec2 px = UV * 4096.0;
		vec2 dx = dFdx(px);
		vec2 dy = dFdy(px);
		bool wood = px.y < 1024.0 || (px.y >= 3072.0 && px.y < 3584.0 && px.x >= 2048.0 && px.x < 3072.0);
		bool straw = (px.y >= 3072.0 && px.x < 2048.0) || (px.y >= 2048.0 && px.y < 3072.0 && px.x >= 2048.0);
		bool plain = px.y >= 3584.0 && px.x >= 2560.0;  // shadow, blades and glass stay smooth
		vec4 colour;
		vec4 bumps;
		if (wood) {
			colour = textureGrad(wood_grain, px / 620.0, dx / 620.0, dy / 620.0);
			bumps = textureGrad(wood_relief, px / 620.0, dx / 620.0, dy / 620.0);
		} else if (straw) {
			colour = textureGrad(straw_grain, px / 900.0, dx / 900.0, dy / 900.0);
			bumps = textureGrad(straw_relief, px / 900.0, dx / 900.0, dy / 900.0);
		} else {
			colour = textureGrad(mineral_grain, px / 300.0, dx / 300.0, dy / 300.0);
			bumps = textureGrad(mineral_relief, px / 300.0, dx / 300.0, dy / 300.0);
		}
		// glazed and woven things keep less of the mineral speckle than plaster and stone
		bool small = px.y >= 3072.0 && px.y < 3584.0 && px.x >= 3072.0;
		float amount = plain ? 0.0 : near * (small ? 0.35 : (wood ? wood_boost : (straw ? 1.0 : 0.75)));
		// the grain maps are grey around 0.86 (linear 0.71): divide it out so the colour of the
		// atlas is kept
		float level = mix(1.0, colour.r / (wood || straw ? 0.71 : 0.85), amount * grain_colour);
		base *= level;
		relief += (bumps.rg - 0.5) * grain_depth * amount;
		rough = clamp(rough + (1.0 - level) * 0.35, 0.05, 1.0);
	}

	// Where the rain has pooled on flat stone: darker water, smooth as a mirror.
	float pool = 0.0;
	float damp = wet * (1.0 - 0.65 * street_drying);
	// Cobbles are round: their tops count as flat too, and the water lies across them.
	if (wet > 0.0 && facing_up > 0.55) {
		float spread = noise(ground_at.xz * 0.45) * 0.7 + noise(ground_at.xz * 1.9) * 0.3;
		pool = smoothstep(0.44, 0.54, spread) * wet * (1.0 - 0.85 * street_drying);
	}
	ALBEDO = base * mix(1.0, 0.56, damp) * mix(1.0, 0.35, pool);
	ROUGHNESS = mix(mix(rough, 0.26 + rough * 0.2, damp), 0.02, pool);
	SPECULAR = mix(0.5, 0.65, damp);
	METALLIC = orm.b;
	AO = mix(1.0, orm.r, 0.6) * hollow * mix(0.45, 1.0, sunlit);
	AO_LIGHT_AFFECT = volume * 0.75;
	NORMAL_MAP = vec3(clamp(mix(relief, vec2(0.5), max(damp * 0.85, pool)), 0.0, 1.0), 1.0);
	EMISSION = texture(glow_atlas, UV).rgb * glow_colour * glow_energy;
	// Standing water lies flat over the round stones, or each one shines like a bead of glass.
	NORMAL = normalize(mix(
			NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz,
			max(pool * 0.97, damp * 0.55 * step(0.55, facing_up))));
	// The sky in the water, seen at a slant: what makes a pool read as a pool at night.
	float slant = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION += sky_in_water * slant * (damp * 0.2 + pool);
	// Running water on the timber only (wood strips and cut ends): dark, glossy streaks that run
	// down, and green weed where it lingers. The water sheets of the same piece stay as they are.
	vec2 cell = UV * 4096.0;
	bool timber = cell.y < 1024.0 || (cell.y >= 3072.0 && cell.y < 3584.0 && cell.x >= 2048.0 && cell.x < 3072.0);
	if (soaked > 0.0 && timber) {
		float run = noise(vec2((local_at.x + local_at.z) * 11.0, local_at.y * 1.6));
		float film = soaked * (0.65 + 0.35 * run);
		// ragged patches broken into hanging threads and specks, not flat paint
		float weed = noise(local_at.xy * 2.3 + local_at.z * 1.7);
		float threads = noise(vec2((local_at.x + local_at.z) * 38.0, local_at.y * 7.0));
		float specks = noise(local_at.xy * 55.0 + local_at.z * 41.0);
		weed = smoothstep(0.55, 0.85, weed) * smoothstep(0.35, 0.75, threads * 0.65 + specks * 0.5) * soaked;
		ALBEDO *= mix(1.0, 0.5, film);
		ALBEDO = mix(ALBEDO, vec3(0.022, 0.050, 0.010) * (0.5 + specks), weed * 0.9);
		ROUGHNESS = mix(ROUGHNESS, 0.18 + 0.40 * (1.0 - run) + weed * 0.35, film);
		SPECULAR = mix(SPECULAR, 0.75, film);
	}
	vec2 where = UV * 4096.0;
	bool masonry = where.y >= 1024.0 && (where.y < 2048.0 || (where.y < 3072.0 && where.x < 2048.0));
	if (grime > 0.0 && masonry && facing_up < 0.6) {
		float along = ground_at.x + ground_at.z;
		float height = ground_at.y - foot_y;
		// stones of a wall are never one colour: warmer and cooler, lighter and darker
		float quarry = noise(vec2(along * 1.3, height * 2.7));
		float patch = noise(vec2(along * 0.35, height * 0.55) + 17.0);
		ALBEDO *= mix(vec3(1.0), mix(vec3(0.74, 0.76, 0.86), vec3(1.14, 1.05, 0.92), quarry), grime);
		// what the rain carries down the face, and the splash at the foot
		float streak = noise(vec2(along * 7.0, height * 0.45)) * noise(vec2(along * 2.1, height * 0.2) + 5.0);
		streak = smoothstep(0.22, 0.55, streak);
		float splash = 1.0 - smoothstep(0.1, 1.3, height + (patch - 0.5) * 1.1);
		float dirt = max(streak * 0.8, splash) * grime;
		ALBEDO = mix(ALBEDO, ALBEDO * vec3(0.46, 0.46, 0.50), dirt);
		ROUGHNESS = mix(ROUGHNESS, ROUGHNESS * 0.6, streak * grime);
	}
	if (frost > 0.0) {
		// lie the noise on the face, or walls get diagonal stripes that read as falling snow
		vec2 face = facing_up > 0.5 ? ground_at.xz : vec2(ground_at.x + ground_at.z, ground_at.y);
		float broad = noise(face * 1.6);
		float fine = noise(face * 11.0);
		// the snow modelled on the pieces is painted on the cream of the plaster: cold it down
		float painted = smoothstep(0.0, 0.04, COLOR.b - COLOR.r) * smoothstep(0.50, 0.62, COLOR.g);
		ALBEDO = mix(ALBEDO, COLOR.rgb * vec3(0.76, 0.80, 0.88), painted);
		// summer green turns to frozen straw
		float green = clamp((ALBEDO.g - max(ALBEDO.r, ALBEDO.b)) * 9.0, 0.0, 1.0);
		float grey = dot(ALBEDO, vec3(0.3, 0.6, 0.1));
		ALBEDO = mix(ALBEDO, vec3(grey) * vec3(1.20, 1.08, 0.88), green * frost);
		// snow lies on what faces up, thin and broken on the slopes; rime climbs from the foot
		// steep hides and roofs shed it: on the board the tents are dark leather with a little white
		float lie = smoothstep(0.66, 1.0, facing_up + (broad - 0.5) * 0.7 + (fine - 0.5) * 0.3);
		float climb = 1.0 - smoothstep(0.0, 0.9, ground_at.y - foot_y + (broad - 0.5) * 0.9);
		float rime = smoothstep(0.70, 0.95, fine * 0.55 + broad * 0.5);
		float snow = clamp(max(lie, max(climb * 0.85, rime * 0.55)) * frost * (1.0 - swept), 0.0, 1.0);
		ALBEDO = mix(ALBEDO, vec3(0.64, 0.72, 0.84) * (0.9 + fine * 0.2), snow);
		ROUGHNESS = mix(ROUGHNESS, 0.55, snow);
		NORMAL_MAP = mix(NORMAL_MAP, vec3(0.5, 0.5, 1.0), lie * frost * (1.0 - swept) * 0.7);
		EMISSION += vec3(0.5, 0.6, 0.8) * step(0.93, noise(face * 60.0)) * snow * 0.25;
	}
	// Last, over the weather: what the ground heaps against the foot of the piece.
	vec3 facing = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	// Snow is lower on what people use and move than on the ice that has always been there.
	float reach = mix(1.0, 0.4, foot_land.w);
	vec2 foot = foot_touch(ground_at, foot_y, over_ground, facing, reach, length(VERTEX));
	if (foot.x + foot.y > 0.0) {
		float heap = foot.x * (1.0 - swept);
		ALBEDO = mix(ALBEDO, foot_heaped, heap) * mix(vec3(1.0), foot_line, foot.y);
		ROUGHNESS = mix(ROUGHNESS, 0.95, heap);
		NORMAL_MAP_DEPTH = 1.0 - heap * 0.7;
		NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, heap * foot_land.w));
	}
}
