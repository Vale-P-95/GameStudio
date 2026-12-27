// Leaf sprays of the trees built by tools/blender/trees/make_tree.py.
// The texture carries painted leaves with their own thin sepia edge; the normals point out of
// the clumps, so sun and shade read the masses of the crown as in the concepts.
// Vertex colour: R = sway, G = openness (0 inside the crown, 1 outside), B = random per spray.
// Opaque with alpha scissor (never blended): shadows, depth and MSAA all work.
shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/gradual.gdshaderinc"
#include "res://assets/art/shaders/leaf_tones.gdshaderinc"

group_uniforms surface;
uniform sampler2D leaves_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// A fixed slot: the bark of the same tree numbers its own tint 0 and would write over this one.
// Multiplies the painted leaves: one model gives green, olive and golden trees.
instance uniform vec3 leaf_tint : source_color, instance_index(9) = vec3(1.0);
uniform vec3 deep_tint : source_color = vec3(0.78, 0.76, 0.80);
uniform vec3 sunny_tint : source_color = vec3(1.0, 0.97, 0.80);
uniform float tone_variation : hint_range(0.0, 0.6) = 0.24;
uniform float alpha_cut : hint_range(0.05, 0.95) = 0.45;
// How much a card seen edge-on dissolves: 1 for leaf sprays, 0 for plants made of flat leaves.
uniform float edge_dissolve : hint_range(0.0, 1.0) = 1.0;
// Share of the sprays left out in slow waves through the crown: the leaves part in layers with sky
// between them, in another place on every tree. 0 keeps the crown as it was modelled.
uniform float cloud_gaps : hint_range(0.0, 1.0) = 0.0;

group_uniforms wind;
// Sway of the top of the tree in metres at wind strength 1, and trembling of the leaves.
uniform float sway_amplitude = 0.22;
uniform float flutter = 0.02;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.62, 0.58, 0.72);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.94, 0.86);
uniform vec3 light_tint = vec3(1.66, 1.52, 1.16);
uniform float band_low : hint_range(0.0, 1.0) = 0.22;
uniform float band_high : hint_range(0.0, 1.0) = 0.62;
uniform float band_softness : hint_range(0.001, 0.4) = 0.16;
// Sun that shines through the leaves when the tree stands against the light.
uniform vec3 through_color : source_color = vec3(0.93, 0.86, 0.36);
uniform float through_strength : hint_range(0.0, 2.0) = 0.55;

varying float v_open;
varying float v_tone;
varying flat vec3 v_tint;
varying float v_gap;
varying float v_patch;

void vertex() {
	VERTEX = gradual(VERTEX, CUSTOM2, CUSTOM3.xy, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz,
			PROJECTION_MATRIX[1][1], IN_SHADOW_PASS ? 0.0 : VIEWPORT_SIZE.y);
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	// What another level draws is all in one point: no wind must open it, and no work is due.
	if (VERTEX != vec3(0.0)) {
		v_open = COLOR.g;
		v_tone = COLOR.b;
		// A far block joins trees of several tints: theirs travels with each instance.
		v_tint = INSTANCE_CUSTOM.a > 0.5 ? INSTANCE_CUSTOM.rgb : leaf_tint;
		vec3 origin = MODEL_MATRIX[3].xyz;
		v_gap = 0.0;
		if (cloud_gaps > 0.0) {
			// Flat layers: the waves are twice as short upwards as they are wide.
			vec3 at = VERTEX * vec3(1.5, 3.1, 1.5) + origin.xzx * vec3(1.7, 2.3, 0.9);
			float field = sin(at.x + 1.3 * sin(at.z * 0.7)) * sin(at.z + sin(at.y * 0.6))
					+ sin(at.y + 1.2 * sin(at.x * 0.8 + at.z * 0.5));
			v_gap = smoothstep(1.35 - cloud_gaps * 1.6, 1.75 - cloud_gaps * 1.2, field);
		}
		vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		if (!IN_SHADOW_PASS) {
			v_patch = leaf_patch(world);
		}
		vec3 offset = wind_offset(origin, world, COLOR.r, sway_amplitude, TIME);
		float shake = sin(TIME * 5.3 + COLOR.b * 40.0 + dot(world, vec3(1.7, 2.3, 1.1)));
		offset += vec3(shake, shake * 0.6, -shake) * flutter * wind_field.z * COLOR.g;
		VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
	}
}

void fragment() {
	vec4 tex = texture(leaves_tex, UV);
	// Sprays seen edge-on give thin lines: they dissolve instead.
	vec3 face = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	float edge_on = 1.0 - smoothstep(0.08, 0.34, abs(dot(face, VIEW)));
	// Mipmaps thin the leaves out: give the cover back with distance.
	vec2 texel = UV * vec2(textureSize(leaves_tex, 0));
	float mip = max(0.0, 0.5 * log2(max(dot(dFdx(texel), dFdx(texel)), dot(dFdy(texel), dFdy(texel)))));
	ALPHA = clamp(tex.a * (1.0 + mip * 0.22) - edge_on * 0.7 * edge_dissolve, 0.0, 1.0);
	// Every spray gives way at its own moment, so the edge of a gap is leaves and not a cut.
	ALPHA *= 1.0 - step(0.35 + 0.6 * fract(v_tone * 13.0), v_gap);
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
	AO = mix(0.70, 1.0, open_part);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float lit = clamp(facing * 0.62 + 0.38, 0.0, 1.0) * mix(0.18, 1.0, ATTENUATION);
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// The lower the sun, the more of it passes through.
	float sun_height = dot(LIGHT, normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
	float glow = through_strength * mix(2.4, 0.8, smoothstep(0.15, 0.75, sun_height));
	float thin = 0.45 + 0.55 * clamp(-dot(NORMAL, LIGHT), 0.0, 1.0);
	float through = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 2.5) * glow * thin * 1.5 * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR * (tone * reach + through_color * through) * (1.0 / PI);
}
