// PROTOTYPE - NOT FOR PRODUCTION
// kit_surface.gdshader plus the relief of the atlas inside the pixel shader. Everything that is
// not marked RELIEF is the shader of the game, unchanged.
// Outdoor building kit: the atlas material of the GLB (albedo tinted by vertex colour, clean
// relief, ORM) plus a close-up grain chosen by the atlas zone the pixel reads, so wood gets
// fibres along its length, thatch gets straws and stone and plaster get a mineral grain. The
// atlas UVs already follow the fibre, so no model or second UV is needed. The grain fades out
// with distance.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://prototypes/rilievo-vero/pixel/relief_march.gdshaderinc"
#include "res://prototypes/rilievo-vero/luce/relief_light.gdshaderinc"
#include "res://prototypes/rilievo-vero/gioco/edifici/kit_relief.gdshaderinc"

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
uniform vec3 sky_in_water : source_color = vec3(0.30, 0.40, 0.72);
uniform float grain_colour : hint_range(0.0, 2.0) = 1.0;
uniform float wood_boost : hint_range(0.0, 2.0) = 1.4;
uniform float grain_depth : hint_range(0.0, 2.0) = 0.8;
uniform float fade_from = 8.0;
uniform float fade_to = 14.0;

// RELIEF. Maps of ibrido/altezze_atlante.py; 1 = the surface of the mesh, 0 = the bottom.
uniform sampler2D height_atlas : hint_default_white, filter_linear_mipmap;
uniform sampler2D horizon_a : hint_default_black, filter_linear_mipmap;
uniform sampler2D horizon_b : hint_default_black, filter_linear_mipmap;
uniform float relief_gain : hint_range(0.0, 3.0) = 1.0;  // 0 = the picture of today
uniform vec4 relief_gains = vec4(1.5, 1.0, 0.9, 1.0);  // timber, stone, turf and thatch, the rest
uniform float relief_sky_least : hint_range(0.0, 1.0) = 0.45;
uniform float relief_soft : hint_range(0.01, 0.2) = 0.1;
// Off: every stone is a dozen flat facets, and a shifted crack breaks at each edge between them.
uniform bool relief_stone_march = false;
uniform int relief_steps_high = 20;
uniform int relief_view = 0;  // bench only: N > 0 lights the pixels with at least N - 1 reads
global uniform vec4 sun_glint;  // xyz = towards the sun

varying vec4 cut_lo;
varying vec4 cut_hi;
varying vec3 cut_u;  // atlas pixels per metre, view space
varying vec3 cut_v;
varying vec3 cut_n;  // normal of the mesh, never the one of the normal map
varying vec4 cut_scale;  // xy metres per pixel of the horizons, z depth ratio, w softness
varying vec3 cut_cavity;
varying float cut_f0;

// which of the eight stones of a row each building starts from, so neighbours do not repeat
varying flat float stone_shift;
varying vec3 ground_at;
varying float facing_up;
varying vec3 local_at;
varying flat float foot_y;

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
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	stone_shift = floor(hash(floor(MODEL_MATRIX[3].xz * 0.37)) * 8.0) / 8.0;
	ground_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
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
	// RELIEF: from here on `uv` is the point found on the relief, `at` the same after the shift.
	vec2 uv = UV;
	KitStrip strip = kit_strip(uv * KIT_PX);
	bool lamp = all(lessThanEqual(abs(uv * KIT_PX - vec2(2048.0, 1536.0)), vec2(44.0)));
	vec3 mesh_n = normalize(NORMAL);
	vec3 gu;
	vec3 gv;
	relief_gradients(VERTEX, uv, mesh_n, gu, gv);
	// metres per atlas pixel of this very piece: a small copy of a stone is also shallower, a
	// stretched one is not deeper
	vec2 metres = 1.0 / max(vec2(length(gu), length(gv)) * KIT_PX, vec2(1e-3));
	vec2 scale = metres / strip.metres;
	float size = clamp(exp2(dot(log2(max(scale, vec2(1e-4))), strip.across)), 0.0, 1.0);
	float gain = uv.y < 0.25 ? relief_gains.x : (uv.y < 0.5 ? relief_gains.y
			: ((uv.y < 0.75) == (uv.x >= 0.5) ? relief_gains.z : relief_gains.w));
	float full = lamp ? 0.0 : strip.depth * size * gain * relief_gain;
	float away = length(VERTEX);
	float pixel_rad = 0.5 * abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y;
	float in_pixels = full * pixel_rad / max(away, 1e-3);
	float slant_in = length(VIEW - mesh_n * dot(VIEW, mesh_n));
	float march_on = smoothstep(2.0, 4.0, in_pixels * slant_in);
	if (uv.y >= 0.25 && uv.y < 0.5 && !relief_stone_march) {
		march_on = 0.0;
	}
	float light_on = smoothstep(0.7, 2.0, in_pixels);
	float walked = 0.0;
	float under = 0.0;
	int reads = 0;
	if (march_on > 0.0 && !IN_SHADOW_PASS && dot(VIEW, mesh_n) > 0.02) {
		float depth = full * march_on;
		vec2 slide = at - uv;
		float curve = 0.0;
#ifdef KIT_CUT
		// ragged outline of round pieces, from the smooth normals of the mesh
		vec3 px_at = dFdx(VERTEX);
		vec3 py_at = dFdy(VERTEX);
		vec3 side_a = cross(py_at, mesh_n);
		vec3 side_b = cross(mesh_n, px_at);
		float det = dot(px_at, side_a);
		vec3 heading = normalize(mesh_n * dot(VIEW, mesh_n) - VIEW);
		vec3 turn = dFdx(NORMAL) * dot(heading, side_a) + dFdy(NORMAL) * dot(heading, side_b);
		curve = clamp(dot(turn, heading) / (abs(det) > 1e-20 ? det : 1e-20), 0.0, 20.0);
#endif
		ReliefRay ray = relief_ray(at, VIEW, mesh_n, gu, gv, 1.0, curve, depth);
		vec2 map_size = vec2(textureSize(height_atlas, 0));
		float lod = relief_lod(map_size, ddx, ddy, 0.25);
		ReliefBox box;
		box.box = vec4(strip.rect.xy / KIT_PX + slide, strip.rect.zw / KIT_PX);
		box.wrap = vec2(strip.wrap, 0.0);
		box.inset = vec2(0.5 * exp2(lod)) / map_size;
		int steps = relief_steps(ray, strip.stride * size, 4, relief_steps_high);
		ReliefHit hit = relief_march(height_atlas, ray, box, lod, steps, 0.25);
		reads = hit.reads;
#ifdef KIT_CUT
		if (!hit.hit) {
			discard;
		}
#endif
		walked = hit.s;
		under = depth * (1.0 - hit.z);
		at = relief_box_uv(relief_hit_uv(ray, hit.s), box);
		uv = at - slide;
	}
	vec3 orm = textureGrad(orm_atlas, at, ddx, ddy).rgb;
	vec3 base = textureGrad(albedo_atlas, at, ddx, ddy).rgb * COLOR.rgb * tint;
	if (uv.y >= 0.25 && uv.y < 0.5) {
		base *= stone_tint;
	}
	vec2 relief = textureGrad(normal_atlas, at, ddx, ddy).rg;
	float rough = orm.g;

	float near = 1.0 - smoothstep(fade_from, fade_to, length(VERTEX));
	if (near > 0.0) {
		// pixel of the 4096 atlas: wood strips above 1024, stone to 2048, plaster and turf to
		// 3072, then thatch on the left and the small cells on the right
		vec2 px = uv * 4096.0;
		vec2 dx = ddx * 4096.0;
		vec2 dy = ddy * 4096.0;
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
	AO = mix(1.0, orm.r, 0.6);
	NORMAL_MAP = vec3(clamp(mix(relief, vec2(0.5), max(damp * 0.85, pool)), 0.0, 1.0), 1.0);
	EMISSION = textureGrad(glow_atlas, uv, ddx, ddy).rgb * glow_colour * glow_energy;
	// Standing water lies flat over the round stones, or each one shines like a bead of glass.
	NORMAL = normalize(mix(
			NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz,
			max(pool * 0.97, damp * 0.55 * step(0.55, facing_up))));
	// The sky in the water, seen at a slant: what makes a pool read as a pool at night.
	float slant = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION += sky_in_water * slant * (damp * 0.2 + pool);
	// Running water on the timber only (wood strips and cut ends): dark, glossy streaks that run
	// down, and green weed where it lingers. The water sheets of the same piece stay as they are.
	vec2 cell = uv * 4096.0;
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
	vec2 where = uv * 4096.0;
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
		// summer green turns to frozen straw
		float green = clamp((ALBEDO.g - max(ALBEDO.r, ALBEDO.b)) * 9.0, 0.0, 1.0);
		float grey = dot(ALBEDO, vec3(0.3, 0.6, 0.1));
		ALBEDO = mix(ALBEDO, vec3(grey) * vec3(1.20, 1.08, 0.88), green * frost);
		// snow lies on what faces up, thin and broken on the slopes; rime climbs from the foot
		float lie = smoothstep(0.35, 0.85, facing_up + (broad - 0.5) * 0.7 + (fine - 0.5) * 0.3);
		float climb = 1.0 - smoothstep(0.0, 0.9, ground_at.y - foot_y + (broad - 0.5) * 0.9);
		float rime = smoothstep(0.70, 0.95, fine * 0.55 + broad * 0.5);
		float snow = clamp(max(lie, max(climb * 0.85, rime * 0.55)) * frost, 0.0, 1.0);
		ALBEDO = mix(ALBEDO, vec3(0.64, 0.72, 0.84) * (0.9 + fine * 0.2), snow);
		ROUGHNESS = mix(ROUGHNESS, 0.55, snow);
		NORMAL_MAP = mix(NORMAL_MAP, vec3(0.5, 0.5, 1.0), lie * frost * 0.7);
		EMISSION += vec3(0.5, 0.6, 0.8) * step(0.93, noise(face * 60.0)) * snow * 0.25;
	}
	// RELIEF: own shadow and occlusion, last because they need the final colour.
	cut_lo = vec4(0.0);
	cut_hi = vec4(0.0);
	cut_cavity = vec3(1.0);
	cut_u = gu * KIT_PX;
	cut_v = gv * KIT_PX;
	cut_n = mesh_n;
	cut_scale = vec4(strip.metres, 0.0, relief_soft);
	cut_f0 = 0.16 * SPECULAR * SPECULAR;
	light_on *= 1.0 - pool;
	if (light_on > 0.0) {
		relief_horizon(horizon_a, horizon_b, at, ddx, ddy, cut_lo, cut_hi);
		float deep = full / max(strip.depth, 1e-4) * light_on;
		cut_scale = vec4(strip.metres, deep, relief_softness(horizon_a, cut_lo, cut_hi, ddx, ddy, relief_soft));
		float gentle = deep / max(size, 0.1);
		float sky = relief_sky(cut_lo * gentle, cut_hi * gentle);
		float open = mix(relief_sky_least, 1.0, sky);
		cut_cavity = max(relief_bounce(open, clamp(ALBEDO, vec3(0.0), vec3(1.0))), vec3(0.05));
		ALBEDO *= cut_cavity;
		SPECULAR *= open;
	}
	if (under > 0.0) {
		// where the sunbeam that reaches this point crosses the mesh: other shadows follow the
		// relief and the mesh does not shade its own hollows
		vec3 sun_view = normalize((VIEW_MATRIX * vec4(sun_glint.xyz, 0.0)).xyz);
		LIGHT_VERTEX = VERTEX - VIEW * walked + sun_view * (under / max(dot(sun_view, mesh_n), 0.15));
	}
	if (relief_view > 0) {
		ALBEDO = vec3(0.0);
		SPECULAR = 0.0;
		EMISSION = vec3(0.0, reads >= relief_view - 1 ? 8.0 : 0.0, 0.0);
	}
}

// RELIEF: Burley + GGX as the engine does them (see luce/light_pbr), under the relief's own shadow.
void light() {
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	if (relief_view == 0 && ATTENUATION > 0.0 && nl > 0.0) {
		float shade = ATTENUATION;
		if (cut_scale.z > 0.0) {
			float up = dot(LIGHT, cut_n);
			float flat_len = sqrt(max(1.0 - up * up, 0.0));
			float own = kit_sun(cut_lo, cut_hi, vec2(dot(LIGHT, cut_u), dot(LIGHT, cut_v)), up, flat_len,
					cut_scale.xy, cut_scale.z, cut_scale.w);
			shade = LIGHT_IS_DIRECTIONAL ? min(shade, own) : shade * own;
		}
		float nv = max(dot(NORMAL, VIEW), 1e-4);
		vec3 h = normalize(VIEW + LIGHT);
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float lh = clamp(dot(LIGHT, h), 0.0, 1.0);
		float fd90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
		float burley = (1.0 + fd90 * pow(1.0 - nv, 5.0)) * (1.0 + fd90 * pow(1.0 - nl, 5.0)) * nl / PI;
		DIFFUSE_LIGHT += LIGHT_COLOR * burley * shade * (1.0 - METALLIC) / cut_cavity;
		float a = ROUGHNESS * ROUGHNESS;
		float k = nh * a;
		float d = a / max(1.0 - nh * nh + k * k, 1e-7);
		float ggx = d * d / PI * 0.5 / mix(2.0 * nl * nv, nl + nv, a);
		vec3 f0 = mix(vec3(cut_f0), ALBEDO / cut_cavity, METALLIC);
		vec3 f90 = clamp(vec3(dot(f0, vec3(50.0 * 0.33))), METALLIC, 1.0);
		vec3 fresnel = f0 + (f90 - f0) * pow(1.0 - lh, 5.0);
		SPECULAR_LIGHT += LIGHT_COLOR * fresnel * ggx * nl * shade * SPECULAR_AMOUNT;
	}
}
