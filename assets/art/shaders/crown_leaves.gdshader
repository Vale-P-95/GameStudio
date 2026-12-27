// Leaf sprays of storybook_leaves.gdshader when the light travels inside the crown (LightInMatter).
// Same meshes, wind, paint and tones. What changes is where the light comes from:
//   sun     shines on the caps of the clumps that the crown leaves open (crown_beam), and through
//           their leaves when it is behind them
//   glow    sun already scattered by the leaves around
//   sky     four pieces of sky dimmed by the crown between them and the leaf, instead of one flat
//           ambient; its mean over the crown is the ambient of today (sky_gain, from the bake)
// The shadow map is asked past the crown, and tells only of walls, hills and other trees.
// By night v_day is 0: the shadow map alone, read at the leaf, so lamps light it as always.
shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"
#include "res://assets/art/shaders/crown_light.gdshaderinc"
#include "res://assets/art/shaders/leaf_tones.gdshaderinc"

// xyz = way to the sun or the moon, w = strength; over 1 a moon of its own (DayNightCycle).
global uniform vec4 sun_glint;
// Light of the four pieces of sky, linear; weighed by CROWN_SKY_SHARE they give the ambient.
global uniform vec3 sky_zenith;
global uniform vec3 sky_sunward;
global uniform vec3 sky_farside;
global uniform vec3 sky_ground;

group_uniforms surface;
uniform sampler2D leaves_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// A fixed slot, the one of storybook_leaves: bark and leaves share the node.
instance uniform vec3 leaf_tint : source_color, instance_index(9) = vec3(1.0);
uniform vec3 deep_tint : source_color = vec3(0.78, 0.76, 0.80);
uniform vec3 sunny_tint : source_color = vec3(1.0, 0.97, 0.80);
uniform float tone_variation : hint_range(0.0, 0.6) = 0.24;
uniform float alpha_cut : hint_range(0.05, 0.95) = 0.45;
uniform float edge_dissolve : hint_range(0.0, 1.0) = 1.0;

group_uniforms wind;
uniform float sway_amplitude = 0.22;
uniform float flutter = 0.02;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.62, 0.58, 0.72);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.94, 0.86);
uniform vec3 light_tint = vec3(1.66, 1.52, 1.16);
uniform float band_low : hint_range(0.0, 1.0) = 0.22;
uniform float band_high : hint_range(0.0, 1.0) = 0.62;
uniform float band_softness : hint_range(0.001, 0.4) = 0.16;
// Lamps only: the light through a leaf as storybook_leaves paints it.
uniform vec3 through_color : source_color = vec3(0.93, 0.86, 0.36);
uniform float through_strength : hint_range(0.0, 2.0) = 0.55;

group_uniforms crown;
// Path field, its box in the space of the mesh (CrownField).
uniform sampler3D field_tex : filter_linear, repeat_disable;
uniform vec3 field_low;
uniform vec3 field_size = vec3(1.0);
// Mean linear colour of the painted leaves; light through a leaf over the light it gives back.
uniform vec3 crown_paint = vec3(0.10, 0.11, 0.035);
uniform float passing : hint_range(0.0, 2.0) = 1.0;
// From the bake: brings the sky seen by the leaves in sight back to 1, and then to the mean
// openness (AO) that storybook_leaves gives them.
uniform float sky_gain = 2.0;
uniform float openness = 0.9;
// What the skin of a leaf throws back of the sky, before any chlorophyll colours it. It is taken
// from the painted part, so the leaf is as bright as it was: in shade lime turns to sage. The sheen
// of the sun is in the painted tones already.
uniform float skin_sheen : hint_range(0.0, 0.1) = 0.012;
// How much of the shadow tone follows the sky the leaf sees, in amount and in hue.
uniform float fill_share : hint_range(0.0, 1.0) = 0.6;
uniform float fill_hue : hint_range(0.0, 1.0) = 0.2;
// Sprays that catch the sun a little sooner or later than the clump around them.
uniform float spray_break : hint_range(0.0, 2.0) = 0.9;
// Metres past the crown where the shadow map is asked: its caster is a little larger than it.
uniform float past_margin = 0.6;

varying float v_open;
varying float v_tone;
varying float v_patch;
varying flat vec3 v_tint;
// Light of the sky on the leaf, in the units of the ambient.
varying vec3 v_sky;
// Sun that other leaves scattered, to be multiplied by the sun and the albedo.
varying vec3 v_glow;
// Sun through one leaf, the same.
varying flat vec3 v_through;
// Way from the leaf to where the shadow map is asked, in view space.
varying vec3 v_past;
// x: sun on the leaf before the clamp. y: share of the leaves lit from behind, for leaves turned
// any way. z: how much of the sun colour stays in the shadow tone.
varying vec3 v_sun;
// x: 1 by day. y: from the light of the sky to its share of the shadow tone.
varying flat vec2 v_day;
// How bright each colour of light looks on these leaves. Light that changes hue keeps this, or the
// violet of the sky on a green leaf would read as a hole in the crown.
varying flat vec3 v_eye;

void vertex() {
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
	vec3 eye = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, eye);
	// What another level draws is all in one point: no wind must open it, and no work is due.
	if (VERTEX != vec3(0.0)) {
		vec3 rest = VERTEX;
		v_open = COLOR.g;
		v_tone = COLOR.b;
		// A far block joins trees of several tints: theirs travels with each instance.
		v_tint = INSTANCE_CUSTOM.a > 0.5 ? INSTANCE_CUSTOM.rgb : leaf_tint;
		vec3 origin = MODEL_MATRIX[3].xyz;
		vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		if (!IN_SHADOW_PASS) {
			v_patch = leaf_patch(world);
		}
		vec3 offset = wind_offset(origin, world, COLOR.r, sway_amplitude, TIME);
		float shake = sin(TIME * 5.3 + COLOR.b * 40.0 + dot(world, vec3(1.7, 2.3, 1.1)));
		offset += vec3(shake, shake * 0.6, -shake) * flutter * wind_field.z * COLOR.g;
		mat3 to_mesh = inverse(mat3(MODEL_MATRIX));
		VERTEX += to_mesh * offset;

		if (!IN_SHADOW_PASS) {
			vec3 sun = sun_glint.xyz;
			float day = smoothstep(0.2, 0.45, sun_glint.w) * step(sun_glint.w, 1.0);
			vec4 field = crown_unpack(textureLod(field_tex, (rest - field_low) / field_size, 0.0));
			// Directions turned into the mesh, never stretched: a larger tree has the same leaves.
			vec3 way = normalize(to_mesh * sun);
			vec3 up = normalize(to_mesh * vec3(0.0, 1.0, 0.0));
			vec3 low_sun = normalize(to_mesh * vec3(sun.x + 1e-4, 0.0, sun.z));

			// The leaf of this world gives back what its lit tone shows, paint times light_tint. One
			// number holds reflectance plus transmittance under 1 and leaves the hue alone.
			vec3 back = min(crown_paint * v_tint * light_tint, vec3(0.95));
			vec3 across = back * passing;
			vec3 room = (vec3(1.0) - back) / max(across, vec3(1e-4));
			float held = passing * min(1.0, min(room.r, min(room.g, room.b)));
			vec3 leaf = back * (1.0 + held);

			vec4 part = crown_sky(field, NORMAL, up, low_sun, max(leaf.r, max(leaf.g, leaf.b)), held);
			vec3 sky = part.x * sky_zenith + part.y * sky_sunward + part.z * sky_farside + part.w * sky_ground;
			vec3 mean = CROWN_SKY_SHARE.x * sky_zenith + CROWN_SKY_SHARE.y * sky_sunward
					+ CROWN_SKY_SHARE.z * sky_farside + CROWN_SKY_SHARE.w * sky_ground;
			v_eye = LUMA * crown_paint * v_tint;
			v_eye /= max(v_eye.r + v_eye.g + v_eye.b, 1e-4);
			float mean_light = max(dot(mean, v_eye), 1e-4);
			float under_skin = 1.0 / (1.0 + skin_sheen / max(dot(crown_paint * v_tint, LUMA), 0.02));
			sky *= sky_gain;
			float seen = dot(sky, v_eye) / mean_light;
			v_sky = sky * (openness * under_skin);

			vec2 chord = crown_chord(field, way);
			float facing = dot(NORMAL, way);
			v_sun.x = crown_beam(mix(1.0, exp(-chord.x), day), facing) + (COLOR.b - 0.5) * spray_break * day;
			// Leaves turned any way: the mean of those lit from behind is ((1 + x) / 2)^1.65 (Ross).
			v_sun.y = pow(0.5 - 0.5 * dot(normalize(eye - world), sun), 1.65);
			v_sun.z = mix(1.0, (1.0 - fill_hue) * mix(1.0, seen, fill_share), day);
			v_day = vec2(day, day * fill_hue / (mean_light * openness * under_skin));
			v_glow = crown_glow(chord, leaf) * (1.0 + held) * light_tint * day;
			// Under the moon the eye sees shapes and no colours: a green lamp in the night is wrong.
			v_through = light_tint * held;
			v_through = mix(vec3(dot(v_through, LUMA) * 0.4), v_through, day);
			float metres = crown_way_out(rest, way, field_low, field_size) * length(mat3(MODEL_MATRIX) * way);
			v_past = mat3(VIEW_MATRIX) * sun * (metres + past_margin) * day;
		}
	}
}

void fragment() {
	vec4 tex = texture(leaves_tex, UV);
	// Sprays seen edge-on give thin lines: they dissolve instead.
	vec3 px = dFdx(VERTEX);
	vec3 py = dFdy(VERTEX);
	vec3 wide = cross(px, py);
	vec3 face = normalize(wide);
	float edge_on = 1.0 - smoothstep(0.08, 0.34, abs(dot(face, VIEW)));
	// Mipmaps thin the leaves out: give the cover back with distance.
	vec2 texel = UV * vec2(textureSize(leaves_tex, 0));
	vec2 tx = dFdx(texel);
	vec2 ty = dFdy(texel);
	float mip = max(0.0, 0.5 * log2(max(dot(tx, tx), dot(ty, ty))));
	ALPHA = clamp(tex.a * (1.0 + mip * 0.22) - edge_on * 0.7 * edge_dissolve, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = texel;

	vec3 paint = tex.rgb * v_tint;
	float patch_at = clamp(v_patch * 0.75 + (v_tone - 0.5) * 0.9, -1.0, 1.0);
	paint *= leaf_relief_tone(tex.rgb) * patch_tone(patch_at);
	paint *= 1.0 + (v_tone - 0.5) * tone_variation;
	// Some sprays lean to gold, some to green.
	paint *= mix(vec3(1.06, 1.0, 0.86), vec3(0.94, 1.02, 1.04), fract(v_tone * 7.0));
	float open_part = smoothstep(0.15, 0.85, v_open);
	paint *= mix(deep_tint, vec3(1.0), open_part);
	paint *= mix(vec3(1.0), sunny_tint * 1.12, smoothstep(0.75, 1.0, v_open));
	// Godot turns the normal of back faces: the clump normal is right on both sides.
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	paint = cool_hue(paint * mass_tone(up, open_part), patch_at, up);
	ALBEDO = clamp(paint, 0.0, 1.0);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	IRRADIANCE = vec4(v_sky, 1.0);
	EMISSION = v_sky * skin_sheen;
	LIGHT_VERTEX = VERTEX + v_past;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float beam = clamp(v_sun.x, 0.0, 1.0) * ATTENUATION;
		float lit = clamp(facing * 0.62 + 0.38, 0.0, 1.0) * mix(0.18, 1.0, beam);
		float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
		float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
		// The shadow tone stands for the light around: as much as the leaf sees, and its hue.
		vec3 around = shadow_tint * (LIGHT_COLOR * v_sun.z + v_sky * (dot(LIGHT_COLOR, v_eye) * v_day.y));
		vec3 tone = mix(around, LIGHT_COLOR * mid_tint, t1);
		tone = mix(tone, LIGHT_COLOR * light_tint, t2);
		// Where the sunlit side of a leaf shows, its other side is not seen, and the painted tones
		// already hold the light that the leaves around send to it.
		vec3 passed = v_through * (beam * v_sun.y * (1.0 - t2)) + v_glow * (ATTENUATION * (1.0 - t1));
		DIFFUSE_LIGHT += (tone + LIGHT_COLOR * passed) * (1.0 / PI);
	} else {
		// A lamp, as in storybook_leaves. By day LIGHT_VERTEX stands past the crown, where a lamp
		// would be in the wrong place: the sun drowns it anyway.
		float lit = clamp(facing * 0.62 + 0.38, 0.0, 1.0) * mix(0.18, 1.0, ATTENUATION);
		float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
		float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
		vec3 tone = mix(mix(shadow_tint, mid_tint, t1), light_tint, t2);
		tone *= clamp(ATTENUATION * 4.0, 0.0, 1.0);
		float thin = 0.45 + 0.55 * clamp(-facing, 0.0, 1.0);
		float through = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 2.5) * through_strength * thin * ATTENUATION;
		DIFFUSE_LIGHT += LIGHT_COLOR * (tone + through_color * through * 1.5) * ((1.0 - v_day.x) / PI);
	}
}
