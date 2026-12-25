// PROTOTYPE - NOT FOR PRODUCTION
// Leaf sprays of the trees built by tools/blender/trees/make_tree.py.
// The texture carries painted leaves with their own thin sepia edge; the normals point out of
// the clumps, so sun and shade read the masses of the crown as in the concepts.
// Vertex colour: R = sway, G = openness (0 inside the crown, 1 outside), B = random per spray.
// Opaque with alpha scissor (never blended): shadows, depth and MSAA all work.
//
// Light through the crown (this version): the sun that crosses a leaf is what its own paint lets
// through (Kubelka-Munk), and the sun that reaches a leaf is what the crown in between lets
// through, read from the path field of the vertex (CUSTOM0, baked by crown_field.gd).
// COLOR.a = metres to the open air per unit of optical depth.
shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://comune/light_path.gdshaderinc"

// Direction to the sun or the moon in the world (xyz), written by DayNightCycle.
global uniform vec4 sun_glint;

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

group_uniforms crown;
// Optical depth stored as 255 in CUSTOM0. 0 = no path field: single leaves in the open air.
uniform float path_range = 0.0;
// Metres stored as 255 in COLOR.a, and what is added so that the shadow mesh, a little larger
// than the crown, is left behind too.
uniform float reach_range = 10.0;
uniform float reach_margin = 0.8;
// Mean colour of the painted leaves, linear: what the light meets on its way to this one.
uniform vec3 crown_paint = vec3(0.10, 0.11, 0.035);
// Scattering of one leaf: 0.4 a mature green leaf, 0.6 a young one, 1 a yellow one (PROSPECT).
uniform float leaf_thickness : hint_range(0.05, 3.0) = 0.5;
// The sheen of the skin of a leaf is in the painted colour, but it never entered the leaf.
uniform float skin_sheen : hint_range(0.0, 0.1) = 0.03;
// 1 = the light crosses the card as if it were one leaf, 0 = leaves turned every way.
uniform float card_share : hint_range(0.0, 1.0) = 0.35;
// How the shadow map is read: 0 at the leaf, 1 past the crown, 2 at the leaf over the mean light,
// 3 both, by turns in the two columns of each quad of pixels.
uniform int own_shadow = 3;
// How much of the beam follows the mean of the crown instead of the shadow of single cards.
uniform float beam_mean : hint_range(0.0, 1.0) = 0.4;
// Brightness of a full moon in this game (colour times energy): below it no colours pass.
uniform float moon_light = 0.21;
// Share of the ambient that the path field closes, in place of the painted openness.
uniform float sky_share : hint_range(0.0, 1.0) = 1.0;
// How much the shadow tone, which is light of the sky, is closed by the same foliage.
uniform float fill_share : hint_range(0.0, 1.0) = 0.6;

varying float v_open;
varying float v_tone;
varying flat vec3 v_tint;
// Path field, turned to view space.
varying vec4 v_path;
// Metres from the leaf to past its crown, toward the sun.
varying float v_reach;
// Reflectance plus transmittance of the leaves around, per channel.
varying flat vec3 v_leaf;
// Written by fragment() for light(): transmittance of this point over its albedo, the plane of
// the card and the true view (LIGHT_VERTEX moves VIEW).
varying vec3 f_through;
varying vec3 f_face;
varying vec3 f_view;
// 1 in the columns of pixels that read the shadow map past the crown.
varying float f_past;
// What the crown leaves of the light of the sky.
varying float f_sky;

// Light that crosses a leaf over the light it gives back, from the strongest channel of its colour
// (Kubelka-Munk, T/R = b / sinh(b S)). One number for the three channels: a channel is a wide band
// of which a green leaf blocks a part and lets the rest through, so the two sides keep the same
// hue. Kubelka-Munk channel by channel would take all the red away and the leaf would turn neon.
float leaf_passing(vec3 inner, float sx) {
	float r = clamp(max(inner.r, max(inner.g, inner.b)), 0.005, 0.95);
	float a = 0.5 * (r + 1.0 / r);
	float b = sqrt(a * a - 1.0);
	return b / sinh(b * sx);
}

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	v_open = COLOR.g;
	v_tone = COLOR.b;
	// A far block joins trees of several tints: theirs travels with each instance.
	v_tint = INSTANCE_CUSTOM.a > 0.5 ? INSTANCE_CUSTOM.rgb : leaf_tint;
	vec3 origin = MODEL_MATRIX[3].xyz;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 offset = wind_offset(origin, world, COLOR.r, sway_amplitude, TIME);
	float shake = sin(TIME * 5.3 + COLOR.b * 40.0 + dot(world, vec3(1.7, 2.3, 1.1)));
	offset += vec3(shake, shake * 0.6, -shake) * flutter * wind_field.z * COLOR.g;
	VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;

	// A larger tree has the same optical depth: only the direction is turned, not the size.
	float size = length(MODEL_MATRIX[1].xyz);
	vec4 path = path_unpack(CUSTOM0, path_range);
	path.xyz = mat3(MODEL_MATRIX) * path.xyz / max(size, 1e-4);
	v_reach = path_range > 0.0
			? (path_depth(path, sun_glint.xyz) * COLOR.a * reach_range + reach_margin) * size
			: 0.0;
	v_path = vec4(mat3(VIEW_MATRIX) * path.xyz, path.w);
	vec3 inner = max(crown_paint * v_tint * light_tint - skin_sheen, vec3(0.0));
	v_leaf = min(inner * (1.0 + leaf_passing(inner, leaf_thickness)), vec3(0.98));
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
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = texel;

	vec3 paint = tex.rgb * v_tint;
	paint *= 1.0 + (v_tone - 0.5) * tone_variation;
	// Some sprays lean to gold, some to green.
	paint *= mix(vec3(1.06, 1.0, 0.86), vec3(0.94, 1.02, 1.04), fract(v_tone * 7.0));
	// The leaf of this world reflects what its lit tone shows, paint times light_tint: that is the
	// reflectance to turn into a transmittance, or the two sides of a leaf would not match.
	vec3 inner = max(paint * light_tint - skin_sheen, vec3(0.0));
	vec3 through = inner * leaf_passing(inner, leaf_thickness);
	float open_part = smoothstep(0.15, 0.85, v_open);
	paint *= mix(deep_tint, vec3(1.0), open_part);
	paint *= mix(vec3(1.0), sunny_tint * 1.12, smoothstep(0.75, 1.0, v_open));
	ALBEDO = clamp(paint, 0.0, 1.0);
	// Godot turns the normal of back faces: the clump normal is right on both sides.
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	// The sky is a wide light: the depth straight up, softened toward its mean over the sky.
	float up_depth = path_depth(v_path, mat3(VIEW_MATRIX) * vec3(0.0, 0.667, 0.0));
	float sky = 0.55 + 0.60 * exp(-0.8 * up_depth);
	AO = mix(mix(0.70, 1.0, open_part), sky, path_range > 0.0 ? sky_share : 0.0);

	f_sky = path_range > 0.0 ? mix(1.0, sky, fill_share) : 1.0;
	f_through = per_albedo(through, ALBEDO);
	f_face = face;
	f_view = VIEW;
	// The engine reads the shadow map once per light. Two neighbours of a quad read it in two
	// places and tell each other through a derivative: same number of fetches, both answers.
	// Dividing by the derivative finds the column where one colour covers two or four pixels (VRS).
	f_past = own_shadow == 3 ? mod(floor(FRAGCOORD.x / max(abs(dFdx(FRAGCOORD.x)), 1.0)), 2.0)
			: float(own_shadow == 1);
	LIGHT_VERTEX = VERTEX + mat3(VIEW_MATRIX) * sun_glint.xyz * v_reach * f_past;
}

void light() {
	// What the crown lets through on the way here. x: sun never touched, yzw: sun that met leaves
	// before and comes from everywhere.
	vec4 crown = path_split(path_depth(v_path, LIGHT), v_leaf);
	// `near` = shadow at the leaf, its own crown included. `open` = shadow past the crown: only
	// the other things, hills, walls, other trees.
	float near = ATTENUATION;
	float open = ATTENUATION;
	if (own_shadow == 1) {
		near = crown.x * open;
	} else if (own_shadow == 2) {
		open = min(1.0, near / max(crown.x, 0.02));
	} else if (own_shadow == 3 && LIGHT_IS_DIRECTIONAL) {
		float other = ATTENUATION + dFdx(ATTENUATION) * (1.0 - 2.0 * f_past);
		near = mix(near, other, f_past);
		// Where the leaf sees the sun nothing stands in between, neither near nor far.
		open = max(mix(other, open, f_past), near);
	}
	float beam = mix(near, crown.x * open, beam_mean);

	float facing = dot(NORMAL, LIGHT);
	float lit = clamp(facing * 0.62 + 0.38, 0.0, 1.0) * mix(0.18, 1.0, near);
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint * f_sky, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);

	// Sun through the leaf. The painted leaves of a card are turned every way: the mean over all
	// of them, as the eye turns away from the sun, is ((1 + x) / 2)^1.65 of its peak (Ross, leaves
	// spread over the sphere). The card itself is one more leaf, lit from behind only when the sun
	// is on the other side, and full from the same angle where the ramp turns to its light tone.
	float toward = pow(clamp(0.5 - 0.5 * dot(f_view, LIGHT), 0.0, 1.0), 1.65);
	float side = dot(f_face, LIGHT) * sign(dot(f_face, f_view));
	float full = (band_high + band_softness - 0.38) / 0.62;
	float cross_cos = mix(toward, clamp(-side / full, 0.0, 1.0), card_share);
	float behind = 0.5 - 0.5 * facing;
	vec3 inner = crown.yzw * open;
	vec3 passed = f_through * (beam * cross_cos + inner * behind);
	passed += light_tint * inner * (1.0 - behind);
	// The light tone is the sunlit side of a leaf: where it shows, the other side is not seen.
	passed *= 1.0 - t2;
	// Under the moon the eye sees shapes and no colours: a green lamp in the night is wrong.
	const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
	float colours = smoothstep(moon_light, moon_light * 2.0, dot(LIGHT_COLOR, LUMA) / PI);
	passed = mix(vec3(dot(passed, LUMA) * 0.6), passed, colours);
	vec3 all = LIGHT_COLOR * (tone * reach + passed) * (1.0 / PI);
	if (own_shadow == 3 && !LIGHT_IS_DIRECTIONAL) {
		// A lamp is measured from the moved point too: those columns take what their neighbour got.
		all = mix(all, max(all - dFdx(all), vec3(0.0)), f_past);
	}
	DIFFUSE_LIGHT += all;
}
