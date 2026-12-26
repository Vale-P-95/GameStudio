// Blades of the grass patches built by GrassMeshes while LightInMatter is on: storybook_grass with
// the light of a meadow that has depth (meadow_light.gdshaderinc). The sun dies among the blades,
// each blade is a gutter that sends light back or lets it through, the sky fades toward the roots.
// The paint, the wind and the distances are those of storybook_grass: keep the two in step.
// Vertex colour: R = height along the blade, G = random per blade, B = ear (seed head) mask,
// A = edge of the blade a corner is on (0 or 1; 0.5 in the middle).
// Instance custom data: rgb = tint of the zone, a = height of the grass around (m).
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/water_waves.gdshaderinc"
#include "res://assets/art/shaders/meadow_light.gdshaderinc"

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
// Waves of the gusts running across a meadow: how far they bow the blades (m) and how much
// paler the bowed tips turn.
uniform float wave_bow = 0.24;
uniform float wave_sheen : hint_range(0.0, 0.6) = 0.24;
// 1 for the leaves that lie on the lake and rise with its waves.
uniform float floats : hint_range(0.0, 1.0) = 0.0;

group_uniforms distance;
// The blades sink into the ground between these distances from the eye (m).
uniform vec2 fade_out = vec2(60.0, 80.0);
uniform vec2 fade_in = vec2(0.0, 0.0);
uniform vec2 near_clear = vec2(0.7, 2.4);
// Past these distances a share of the blades lies down, one blade at a time: far off they are
// thinner than a pixel and cost more than they show. Off with thin_share 0.
uniform vec2 thin_over = vec2(20.0, 32.0);
uniform float thin_share : hint_range(0.0, 0.7) = 0.0;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.55, 0.76);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.94, 0.88);
uniform vec3 light_tint = vec3(1.38, 1.30, 1.14);

group_uniforms meadow;
// Square metres of blade over a square metre of ground, at a full pixel of the map.
uniform float leaf_area = 2.5;
// Where the grass of the land stands (MeadowMap); a plant on its own keeps the white of no map.
uniform sampler2D meadow_map : filter_linear, repeat_disable, hint_default_white;
uniform float meadow_size = 1.0;
// Thickness of a blade for the light: 0.6 fresh, 1 dry.
uniform float blade_thickness = 0.8;
// Half angle of the gutter of a blade, as (cosine, sine).
uniform vec2 gutter = vec2(0.80, 0.60);
// Most light the blades in the sun may take over from those in the shade.
uniform float most_return = 2.4;

// Weight of the colours on the brightness of a light.
const vec3 NIGHT_EYE = vec3(0.2126, 0.7152, 0.0722);

varying float v_height;
varying flat float v_tone;
varying float v_ear;
varying vec3 v_patch;
varying float v_wave;
// 1 where blades are thinner than a pixel.
varying flat float v_far;
// Share of the sun and of the sky that gets here through the grass.
varying vec2 v_light;
// Cosines of the face of the blade to the sun and to the eye: linear across the width.
varying vec2 v_face;
// Weight of the sun on this blade, then what it lets through and what comes from the others.
varying vec3 v_sun;
varying vec3 v_through;
varying vec3 v_bounced;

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
	vec3 eye_at = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	shown *= far_shown(root, eye_at);
	// Levels of detail: some blades lie down one by one, and those that stay widen.
	if (CUSTOM2.w > 0.0) {
		float passed = gradual_away(CUSTOM2.w, MODEL_MATRIX, root, eye_at);
		shown *= gradual_share(CUSTOM3.xy, passed);
		VERTEX -= CUSTOM2.xyz * (gradual_width(CUSTOM2.w, passed) - 1.0);
	}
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
	v_patch = vec3(1.0);
	v_wave = 0.0;
	float bare = 0.0;
	if (shown > 0.0) {
		vec4 patch = ground_patch(root.xz);
		bare = patch.a * thins_out;
		v_patch = patch.rgb * zone_tint(INSTANCE_CUSTOM.rgb) * (0.86 + 0.28 * fract(v_tone * 13.0));
		// On bare earth only the hardiest blades stand.
		shown *= 1.0 - patch.a * step(0.12, fract(v_tone * 7.0)) * thins_out;
	}
	if (shown > 0.0) {
		vec3 rest = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 world = rest;
		// Wide leaves lying at the surface would still show on a slope: what is gone sinks deeper.
		world.y = mix(root.y - 0.05, world.y, shown) - 0.35 * (1.0 - smoothstep(0.0, 0.2, shown));
		vec3 pushed = wind_offset(floor(root * 1.5) / 1.5, world, v_height * v_height, sway, TIME) * shown;
		world += pushed;
		// Long fronts across the wind, bent here and there so they never read as stripes.
		float run = dot(root.xz, wind_field.xy);
		float side = dot(root.xz, vec2(-wind_field.y, wind_field.x));
		float front = sin(run * 0.16 - TIME * 1.5 + sin(side * 0.06) * 2.2 + sin(run * 0.047 + side * 0.031));
		v_wave = smoothstep(0.35, 1.0, front) * clamp(wind_field.z, 0.0, 1.6) * (1.0 - floats);
		world.xz += wind_field.xy * v_wave * wave_bow * v_height * v_height * shown;
		world.y -= v_wave * wave_bow * 0.4 * v_height * v_height * shown;
		if (floats > 0.0) {
			world.y += lake_height(world.xz) * floats;
		}
		v_far = smoothstep(5.0, 16.0, away);

		// The grass around: how high, which way it bows, how much of it stands between here and the
		// sun and between here and the eye. A blade bowed by d * height^2 leans 2 d height / length.
		vec3 sun = sun_glint.xyz;
		vec3 eye = normalize(CAMERA_POSITION_WORLD - rest);
		float top = max(INSTANCE_CUSTOM.a, 0.05);
		vec2 bow = (pushed.xz / max(v_height * v_height, 0.01) + wind_field.xy * v_wave * wave_bow)
				* 2.0 * v_height / max(top, 0.2);
		vec2 bow_mean = wind_field.xy * (v_wave * wave_bow + 0.35 * sway * wind_field.z) * 4.0 / max(top, 0.2);
		vec3 axis = normalize(vec3(bow_mean.x, 1.0, bow_mean.y));
		vec3 up = cross(MODEL_MATRIX[2].xyz, MODEL_MATRIX[0].xyz);
		vec2 grade = -up.xz / up.y;
		float climb = meadow_climb(sun, grade);
		float eye_climb = max(abs(eye.y - dot(grade, eye.xz)), MEADOW_LOWEST);
		float facing = meadow_facing(sun, axis);
		float loss = facing / climb;
		float sight = meadow_facing(eye, axis) / eye_climb;
		vec2 shade_at = root.xz + meadow_toward(sun, climb, top);
		float stands = textureLod(meadow_map, meadow_uv(shade_at, meadow_size), 0.0).r;
		stands *= leaf_area * (1.0 - 0.8 * bare);
		float rise = rest.y - root.y;
		float area = meadow_above(rise, top, stands);
		float apart = length(sun.xz / climb - eye.xz / eye_climb) * max(top - rise, 0.0);
		v_light.x = meadow_sunlit(loss * area, sight * area, apart);

		vec3 paint = clamp(blade_paint(v_height, v_tone, v_ear), 0.02, 0.95);
		vec3 back;
		vec3 through;
		// The bristles of an ear are thinner than a blade.
		meadow_blade(paint, blade_thickness * (1.0 - 0.6 * v_ear), back, through);
		vec3 kept = min(back + through, vec3(0.90));
		// The paint of a land is the colour of its meadow as a whole: what the blades eat is half
		// counted in it already, or dark grass would turn black.
		vec3 shared = 0.5 + 0.5 * kept;
		// In a thin stand most of the sun lands on the soil, which hands back its own.
		float full = 1.0 - exp(-loss * 1.3 * stands);
		v_sun = meadow_return(loss * full, sight, shared, most_return);
		v_through = through / paint * meadow_lobe(-dot(sun, eye), mix(0.50, 0.55, v_ear)) * v_sun;
		v_bounced = meadow_bounced(area, facing, climb, kept) * kept / paint;
		v_light.y = meadow_sky(area, shared.g)
				* meadow_return(1.37 * sqrt(1.0 - shared.g) * full, sight, shared, most_return).g;
		// Under the moon the blue of the sky is what colours the grass, and the eye tells no hues in
		// what comes through the blades: without this the night meadow turns orange.
		float day = smoothstep(0.2, 0.45, sun_glint.w) * step(sun_glint.w, 1.0);
		v_light.y = mix(mix(1.0, v_light.y, 0.4), v_light.y, day);
		v_through = mix(vec3(dot(v_through, NIGHT_EYE)), v_through, day);
		v_bounced = mix(vec3(dot(v_bounced, NIGHT_EYE)), v_bounced, day);

		// Face of the blade: across the way it leans, laid back by its own arch and by the wind, and
		// turned one way or the other toward its edges.
		vec3 soft = normalize(mat3(MODEL_MATRIX) * NORMAL);
		vec2 out_way = normalize(soft.xz + vec2(1e-4));
		vec2 lean = out_way * 0.9 * v_height + bow;
		vec3 face = normalize(vec3(-out_way.x, dot(out_way, lean), -out_way.y));
		float edge = (COLOR.a * 2.0 - 1.0) * gutter.y * (1.0 - v_far);
		face = face * gutter.x + vec3(-out_way.y, 0.0, out_way.x) * edge;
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
	vec3 paint = blade_paint(v_height, v_tone, v_ear);
	paint *= 1.0 + v_wave * wave_sheen * smoothstep(0.3, 1.0, v_height);
	ALBEDO = clamp(ground_pigment(paint * v_patch), 0.0, 1.0);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	// Over 1 where the tips take the sky the roots have lost (meadow_return).
	AO = v_light.y;
}

vec3 blade_ramp(float lit) {
	vec3 tone = mix(shadow_tint, mid_tint, smoothstep(0.10, 0.34, lit));
	return mix(tone, light_tint, smoothstep(0.48, 0.80, lit));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		// A blade in the shade of others is so below one height: the lot of each blade is drawn once
		// for all, so the mean over many is the share of the sun and nothing flickers.
		float lot = mix(0.05, 0.95, fract(v_tone * 57.0));
		float sun = mix(smoothstep(lot - 0.1, lot + 0.1, v_light.x), v_light.x, max(v_far, v_ear)) * ATTENUATION;
		// Do we look at the side the sun falls on, or at the one it comes out of? Thinner than a
		// pixel, a blade reads its corners from outside: hence the ceiling. An ear has no sides.
		float same = mix(smoothstep(-0.06, 0.06, v_face.x * v_face.y), 0.5, v_ear);
		float face = mix(min(abs(v_face.x), 1.0), 0.75, v_ear);
		float lit = clamp(0.4 + 0.6 * mix(dot(NORMAL, LIGHT), face * (2.0 * same - 1.0), 0.8), 0.0, 1.0);
		vec3 tone = shadow_tint * v_light.y + v_bounced * ATTENUATION;
		tone += ((blade_ramp(lit) - shadow_tint) * v_sun + v_through * (face * (1.0 - same))) * sun;
		DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
	} else {
		// Lamps know nothing of the meadow: as in storybook_grass.
		float near = clamp(dot(NORMAL, LIGHT) * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR * blade_ramp(near) * clamp(ATTENUATION * 4.0, 0.0, 1.0) * (1.0 / PI);
	}
}
