// PROTOTYPE - NOT FOR PRODUCTION
// Blades of the grass patches built by GrassMeshes. The root takes the colour of the ground
// and the tip the colour of the season; clumps, blades and ears vary one from the other.
// Vertex colour: R = height along the blade, G = random per blade, B = ear (seed head) mask.
// Instance colour: tint of the zone. Opaque geometry, no alpha.
// PROTOTYPE - NOT FOR PRODUCTION. The light side is in meadow.gdshaderinc.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/far_fade.gdshaderinc"

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/water_waves.gdshaderinc"
#include "res://meadow.gdshaderinc"

// Direction to the sun or the moon, set by DayNightCycle: LIGHT does not exist in vertex().
global uniform vec4 sun_glint;

global uniform float demo_clock;

group_uniforms surface;
uniform vec3 root_color : source_color = vec3(0.50, 0.37, 0.20);
uniform vec3 body_color : source_color = vec3(0.76, 0.60, 0.29);
uniform vec3 tip_color : source_color = vec3(0.93, 0.80, 0.47);
uniform vec3 fresh_color : source_color = vec3(0.52, 0.56, 0.27);
uniform vec3 ear_color : source_color = vec3(0.95, 0.80, 0.55);
// Share of blades that are still green.
uniform float freshness : hint_range(0.0, 1.0) = 0.28;

// 0 for the flowers, which grow on bare earth too.
uniform float thins_out : hint_range(0.0, 1.0) = 1.0;

group_uniforms wind;
uniform float sway = 0.16;
// Waves of the gusts running across a meadow: how far they bow the blades (m).
uniform float wave_bow = 0.24;
// 1 for the leaves that lie on the lake and rise with its waves.
uniform float floats : hint_range(0.0, 1.0) = 0.0;

group_uniforms distance;
// The blades sink into the ground between these distances from the eye (m).
uniform vec2 fade_out = vec2(60.0, 80.0);
uniform vec2 fade_in = vec2(0.0, 0.0);
uniform vec2 near_clear = vec2(0.8, 1.7);
// Past these distances a share of the blades lies down, one blade at a time: far off they are
// thinner than a pixel and cost more than they show. Off with thin_share 0.
uniform vec2 thin_over = vec2(20.0, 32.0);
uniform float thin_share : hint_range(0.0, 0.7) = 0.0;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.55, 0.76);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.94, 0.88);
uniform vec3 light_tint = vec3(1.38, 1.30, 1.14);

group_uniforms meadow;
// Square metres of blade over a square metre of ground where the grass is full.
uniform float leaf_area = 1.5;
// Thickness of a blade for the light: 0.6 fresh, 1 dry.
uniform float blade_thickness = 0.8;
// Half angle of the gutter of a blade, as (cosine, sine).
uniform vec2 gutter = vec2(0.80, 0.60);
// Metres: size of the holes between tufts.
uniform float hole_size = 0.075;

varying float v_height;
varying flat float v_tone;
varying flat float v_far;
varying float v_ear;
varying vec3 v_tint;
// Share of the sun that gets here through the grass.
varying float v_sun;
// Cosines of the face of the blade to the sun and to the eye: linear across the width.
varying vec2 v_face;
// What the blade lets through against what it sends back.
varying vec3 v_through;
varying vec3 v_bounced;
varying vec3 v_sky;

vec3 blade_paint(float height, float tone, float ear) {
	float green = step(1.0 - freshness, tone);
	vec3 paint = mix(root_color, mix(body_color, fresh_color, green * 0.85), smoothstep(0.0, 0.42, height));
	paint = mix(paint, tip_color, smoothstep(0.5, 1.0, height) * (1.0 - 0.5 * green));
	return mix(paint, ear_color, ear);
}

void vertex() {
	v_height = COLOR.r;
	v_tone = COLOR.g;
	v_ear = COLOR.b;
	vec3 root = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz;
	float away = distance(root, CAMERA_POSITION_WORLD);
	float shown = 1.0 - smoothstep(fade_out.x, fade_out.y, away + (v_tone - 0.5) * (fade_out.y - fade_out.x));
	if (fade_in.y > 0.0) {
		shown *= smoothstep(fade_in.x, fade_in.y, away + (v_tone - 0.5) * (fade_in.y - fade_in.x));
	}
	shown *= far_shown(root, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	// The seed heads stay: they give the meadow its texture.
	if (v_ear < 0.5 && fract(v_tone * 29.0) < thin_share) {
		shown *= 1.0 - smoothstep(thin_over.x, thin_over.y, away + (v_tone - 0.5) * 8.0);
	}
	// Nothing stands right in front of the eye: the whole patch lies down when it comes close.
	vec3 near_point = MODEL_MATRIX[3].xyz;
	near_point.y += clamp(CAMERA_POSITION_WORLD.y - near_point.y, 0.0, 1.6);
	shown *= smoothstep(near_clear.x, near_clear.y, distance(near_point, CAMERA_POSITION_WORLD));
	// A ring draws many patches that are not to be seen: they cost no colours, no wind and
	// no pixels.
	v_tint = vec3(1.0);
	float bare = 0.0;
	if (shown > 0.0) {
		vec4 patch = ground_patch(root.xz);
		bare = patch.a * thins_out;
		v_tint = patch.rgb * zone_tint(INSTANCE_CUSTOM.rgb) * (0.86 + 0.28 * fract(v_tone * 13.0));
		// On bare earth only the hardiest blades stand.
		shown *= 1.0 - patch.a * step(0.12, fract(v_tone * 7.0)) * thins_out;
	}
	if (shown > 0.0) {
		vec3 rest = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 world = rest;
		// Wide leaves lying at the surface would still show on a slope: what is gone sinks deeper.
		world.y = mix(root.y - 0.05, world.y, shown) - 0.35 * (1.0 - smoothstep(0.0, 0.2, shown));
		vec3 pushed = wind_offset(floor(root * 1.5) / 1.5, world, v_height * v_height, sway, demo_clock) * shown;
		world += pushed;
		// Long fronts across the wind, bent here and there so they never read as stripes.
		float run = dot(root.xz, wind_field.xy);
		float side = dot(root.xz, vec2(-wind_field.y, wind_field.x));
		float front = sin(run * 0.16 - demo_clock * 1.5 + sin(side * 0.06) * 2.2 + sin(run * 0.047 + side * 0.031));
		float wave = smoothstep(0.35, 1.0, front) * clamp(wind_field.z, 0.0, 1.6) * (1.0 - floats);
		world.xz += wind_field.xy * wave * wave_bow * v_height * v_height * shown;
		world.y -= wave * wave_bow * 0.4 * v_height * v_height * shown;
		if (floats > 0.0) {
			world.y += lake_height(world.xz) * floats;
		}
		// Slope of a blade bowed by d * height^2 = 2 d height / length: the length is not known,
		// the meadow is about as high.
		// Height of the grass around, half a metre = 0.25 (GrassRing).
		float top = max(INSTANCE_CUSTOM.a * 2.0, 0.05);
		vec2 drift = pushed.xz / max(v_height * v_height, 0.01) + wind_field.xy * wave * wave_bow;
		vec2 bow = drift * 2.0 * v_height / max(top, 0.2);
		vec2 bow_mean = wind_field.xy * (wave * wave_bow + 0.35 * sway * wind_field.z) * 4.0 / max(top, 0.2);
		vec3 up = cross(MODEL_MATRIX[2].xyz, MODEL_MATRIX[0].xyz);
		vec3 soft = normalize(mat3(MODEL_MATRIX) * NORMAL);

		// The mean over many blades takes the place of the shadow of each one as they turn thin.
		v_far = smoothstep(5.0, 16.0, away);

		// Light inside the meadow, once per vertex.
		vec3 sun = sun_glint.xyz;
		vec3 eye = normalize(CAMERA_POSITION_WORLD - rest);
		vec2 out_way = normalize(soft.xz + vec2(1e-4));
		vec2 grade = -up.xz / up.y;
		float rise = rest.y - root.y;
		float area = meadow_above(rise, top, leaf_area * smoothstep(0.05, 0.55, top) * (1.0 - 0.8 * bare));
		vec3 axis = normalize(vec3(bow_mean.x, 1.0, bow_mean.y));
		float facing = meadow_facing(sun, axis, 0.23);
		float climb = meadow_climb(sun, grade);
		float to_sun = facing * area / climb;
		float eye_climb = max(abs(eye.y - dot(grade, eye.xz)), 0.07);
		float to_eye = meadow_facing(eye, axis, 0.23) * area / eye_climb;
		float apart = length(sun.xz / climb - eye.xz / eye_climb) * max(top - rise, 0.0);
		v_sun = meadow_sunlit(to_sun, to_eye, apart, hole_size);

		vec3 paint = clamp(blade_paint(v_height, v_tone, v_ear), 0.02, 0.95);
		vec3 back;
		vec3 through;
		// The bristles of an ear are thinner than a blade.
		meadow_blade(paint, blade_thickness * (1.0 - 0.6 * v_ear), back, through);
		vec3 kept = min(back + through, vec3(0.90));
		v_bounced = meadow_bounced(area, facing, climb, kept) * kept / paint;
		v_sky = meadow_sky(area, kept);
		v_through = through / paint * meadow_lobe(-dot(sun, eye), mix(0.35, 0.45, v_ear));

		// Face of the blade: across the way it leans, laid back by its own arch and by the wind, and
		// turned one way or the other toward its edges.
		vec2 lean = out_way * 0.9 * v_height + bow;
		vec3 face = normalize(vec3(-out_way.x, dot(out_way, lean), -out_way.y));
		face = face * gutter.x + vec3(-out_way.y, 0.0, out_way.x) * ((COLOR.a * 2.0 - 1.0) * gutter.y * (1.0 - v_far));
		v_face = vec2(dot(face, sun), dot(face, eye));

		soft.y = max(soft.y - 0.5 * dot(soft.xz, bow), 0.05);
		// Back to the space of the patch: transposed, because the engine brings it out inverse.
		NORMAL = normalize(soft * mat3(MODEL_MATRIX));
		// Only the move goes back to the patch: a 3x3 inverse, not the whole matrix.
		VERTEX += inverse(mat3(MODEL_MATRIX)) * (world - rest);
	} else {
		// All the corners in one point: nothing is rasterised.
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	ALBEDO = clamp(ground_pigment(blade_paint(v_height, v_tone, v_ear) * v_tint), 0.0, 1.0);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	AO = v_sky.g;
}

void light() {
	if (!LIGHT_IS_DIRECTIONAL) {
		// Lamps know nothing of the meadow: as today.
		float near = clamp(dot(NORMAL, LIGHT) * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION;
		vec3 glow = mix(mix(shadow_tint, mid_tint, smoothstep(0.10, 0.34, near)), light_tint, smoothstep(0.48, 0.80, near));
		DIFFUSE_LIGHT += LIGHT_COLOR * glow * clamp(ATTENUATION * 4.0, 0.0, 1.0) * (1.0 / PI);
	} else {
		// A blade in the shade of others is so below one height: the lot of each blade is drawn once
		// for all, so the mean over many is v_sun and nothing flickers.
		float lot = mix(0.05, 0.95, fract(v_tone * 57.0));
		float sun = mix(smoothstep(lot - 0.1, lot + 0.1, v_sun), v_sun, max(v_far, v_ear)) * ATTENUATION;
		// Do we look at the side the sun falls on, or at the one it comes out of?
		float same = smoothstep(-0.06, 0.06, v_face.x * v_face.y);
		// Thinner than a pixel, a blade reads its corners from outside: hence the ceiling.
		float face = mix(min(abs(v_face.x), 1.0), 0.75, v_ear);
		same = mix(same, 0.5, v_ear);
		float lit = clamp(0.4 + 0.6 * mix(dot(NORMAL, LIGHT), face * (2.0 * same - 1.0), 0.8), 0.0, 1.0) * sun;
		vec3 tone = mix(shadow_tint * v_sky, mid_tint, smoothstep(0.10, 0.34, lit));
		tone = mix(tone, light_tint, smoothstep(0.48, 0.80, lit));
		tone += v_through * (face * (1.0 - same) * sun) + v_bounced * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
	}
}
