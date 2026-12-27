// Blades of the grass patches built by GrassMeshes. The root takes the colour of the ground
// and the tip the colour of the season; clumps, blades and ears vary one from the other.
// Vertex colour: R = height along the blade, G = random per blade, B = ear (seed head) mask.
// Instance colour: tint of the zone. Opaque geometry, no alpha.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/ground_patches.gdshaderinc"
#include "res://assets/art/shaders/water_waves.gdshaderinc"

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
uniform float wave_sheen : hint_range(0.0, 0.6) = 0.42;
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
uniform float through_strength : hint_range(0.0, 2.0) = 0.5;

varying float v_height;
varying float v_tone;
varying float v_ear;
varying vec3 v_patch;
varying vec3 v_zone;
varying float v_wave;

void vertex() {
	v_height = COLOR.r;
	v_tone = COLOR.g;
	v_ear = COLOR.b;
	v_zone = zone_tint(INSTANCE_CUSTOM.rgb);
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
	if (shown > 0.0) {
		vec4 patch = ground_patch(root.xz);
		v_patch = patch.rgb;
		// On bare earth only the hardiest blades stand.
		shown *= 1.0 - patch.a * step(0.12, fract(v_tone * 7.0)) * thins_out;
	}
	if (shown > 0.0) {
		vec3 rest = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 world = rest;
		// Wide leaves lying at the surface would still show on a slope: what is gone sinks deeper.
		world.y = mix(root.y - 0.05, world.y, shown) - 0.35 * (1.0 - smoothstep(0.0, 0.2, shown));
		world += wind_offset(floor(root * 1.5) / 1.5, world, v_height * v_height, sway, TIME) * shown;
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
		// Only the move goes back to the patch: a 3x3 inverse, not the whole matrix.
		VERTEX += inverse(mat3(MODEL_MATRIX)) * (world - rest);
	} else {
		// All the corners in one point: nothing is rasterised.
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	vec3 blade = mix(body_color, fresh_color, step(1.0 - freshness, v_tone) * 0.85);
	vec3 paint = mix(root_color, blade, smoothstep(0.0, 0.42, v_height));
	paint = mix(paint, tip_color, smoothstep(0.5, 1.0, v_height) * (1.0 - 0.5 * step(1.0 - freshness, v_tone)));
	paint = mix(paint, ear_color, v_ear);
	paint *= 0.86 + 0.28 * fract(v_tone * 13.0);
	paint *= 1.0 + v_wave * wave_sheen * smoothstep(0.3, 1.0, v_height);
	ALBEDO = clamp(ground_pigment(paint * v_patch * v_zone), 0.0, 1.0);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	AO = mix(0.45, 1.0, smoothstep(0.0, 0.6, v_height));
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.6 + 0.4, 0.0, 1.0) * seen;
	float t1 = smoothstep(0.10, 0.34, lit);
	float t2 = smoothstep(0.48, 0.80, lit);
	vec3 tone = mix(mix(shadow_tint, mid_tint, t1), light_tint, t2);
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// The lower the sun, the more of it passes through.
	float sun_height = dot(LIGHT, normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
	float glow = through_strength * mix(2.4, 0.8, smoothstep(0.15, 0.75, sun_height));
	float through = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 3.0) * glow * ATTENUATION * v_height;
	DIFFUSE_LIGHT += LIGHT_COLOR * (tone * reach + tip_color * through) * (1.0 / PI);
}
