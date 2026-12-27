// PROTOTYPE - NOT FOR PRODUCTION
// Leaf sprays of the trees built by tools/blender/trees/make_tree.py.
// The texture carries painted leaves with their own thin sepia edge; the normals point out of
// the clumps, so sun and shade read the masses of the crown as in the concepts.
// Vertex colour: R = sway, G = openness (0 inside the crown, 1 outside), B = random per spray.
// Opaque with alpha scissor (never blended): shadows, depth and MSAA all work.
//
// Light through the crown, second round. Nothing here asks the shadow map about the crown itself:
// the path field (CUSTOM0, baked by bake_2.py) knows, for every direction, how much of it lies
// between a leaf and the light.
//   sun    the share that gets through is not a dimmer sun everywhere: it is the whole sun down
//          some shafts and not down others, and on whole leaves
//   glow   the sun already scattered by the leaves around (path_glow, light_path_v2)
//   sky    four pieces of sky, each dimmed by the same field: zenith, sun side, far side, ground
//   relief every painted leaf is turned its own way (leaf_relief.py), and its two halves folded
// COLOR.a = metres to the open air per unit of optical depth.
shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://comune/light_path_v2.gdshaderinc"

// Direction to the sun or the moon in the world (xyz), written by DayNightCycle.
global uniform vec4 sun_glint;
// Light of the four pieces of sky (linear, ambient energy included). Their mean, weighed .30, .20,
// .20 and .30, is the ambient colour of the hour: DayNightCycle would write them.
global uniform vec3 sky_zenith;
global uniform vec3 sky_sunward;
global uniform vec3 sky_farside;
global uniform vec3 sky_ground;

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
// Which way each painted leaf is turned: RG tilt in the card, B its number (leaf_relief.py).
uniform sampler2D relief_tex : filter_linear_mipmap, repeat_disable;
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
// 1 = each painted leaf passes the sun by its own angle, 0 = by the mean of leaves turned any way.
uniform float leaf_share : hint_range(0.0, 1.0) = 0.6;
// Width of a shaft of sun between the sprays (m), and how much single leaves break its edge.
uniform float shaft_size : hint_range(0.2, 4.0) = 0.7;
uniform float leaf_break : hint_range(0.0, 3.0) = 1.4;
// How much the turn of a leaf moves the three tones of the lit side.
uniform float relief : hint_range(0.0, 1.0) = 0.45;
// A crown never sees the whole sky at once: brings its mean at noon back to the flat ambient.
uniform float sky_gain = 1.65;
// Share of the shadow tone that follows the sky seen by the leaf, in amount and in hue.
uniform float fill_share : hint_range(0.0, 1.0) = 0.7;
uniform float fill_hue : hint_range(0.0, 1.0) = 0.65;
// Brightness of a full moon in this game (colour times energy): below it no colours pass.
uniform float moon_light = 0.21;

varying float v_open;
varying float v_tone;
varying flat vec3 v_tint;
// Path field, turned to view space.
varying vec4 v_path;
// Share of zenith, sun side, far side and ground that reaches the leaf through the crown.
varying vec4 v_sky;
// Step of the shadow lookup past the crown, in view space.
varying vec3 v_past;
// Where the leaf stands across the sun: all that lies along one ray shares it.
varying vec2 v_shaft;
// 1 by day: the field shades the crown. 0 by night: the shadow map alone, read at the leaf, so
// that a lamp close by lights it as it always did.
varying flat float v_day;
// Reflectance plus transmittance of the leaves around, per channel.
varying flat vec3 v_leaf;
// Written by fragment() for light(): transmittance of this point over its albedo; the plane of the
// painted leaf; the true view (LIGHT_VERTEX moves VIEW); the number of its ray
// of sun; what the sky gives, in units of the ambient.
varying vec3 f_through;
varying vec3 f_leaf;
varying vec3 f_view;
varying float f_number;
varying vec3 f_sky;

// Softer direction and core of a wide light low on the horizon (sky_fit.py).
const float SIDE_K = 0.84;
const float SIDE_M = 0.98;
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);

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

// A number between 0 and 1 for a ray of sun, spread evenly (within 0.03), smooth across the rays:
// the ray gets as deep in the crown as the share of light is above it. `leaf` in the same way
// tells the leaves of one ray apart; `weight` of the leaves against the ray.
float ray_number(vec2 at, float leaf, float weight) {
	float x = sin(at.x + 0.31 * at.y + 1.7 * sin(0.83 * at.y - 0.37 * at.x))
			+ sin(1.09 * at.y - 0.53 * at.x + 1.3 * sin(0.71 * at.x + 0.45 * at.y + 2.0));
	x += weight * (leaf - 0.5);
	// Never quite 0 nor 1: in the open air every leaf has the sun, at endless depth none.
	return 0.001 + 0.998 * smoothstep(-2.15, 2.15, x * inversesqrt(1.0 + weight * weight / 12.0));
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
	vec4 path = path_range > 0.0 ? path_chord_unpack(CUSTOM0, path_range) : vec4(0.0);
	path.xyz = mat3(MODEL_MATRIX) * path.xyz / max(size, 1e-4);
	v_day = path_range > 0.0
			? smoothstep(0.2, 0.45, sun_glint.w) * step(sun_glint.w, 1.0) : 0.0;
	float past = path_chord(path, sun_glint.xyz).x * COLOR.a * reach_range + reach_margin;
	v_past = mat3(VIEW_MATRIX) * sun_glint.xyz * past * size * v_day;
	vec3 side = normalize(cross(sun_glint.xyz, vec3(1e-3, 1.0, 0.0)));
	vec3 rest = world - origin;
	// From the foot of the tree and not of the world, or a sun that moves by a degree would drag
	// the shafts of a far tree across it.
	v_shaft = vec2(dot(rest, side), dot(rest, cross(side, sun_glint.xyz))) * (2.6 / shaft_size)
			+ fract(origin.xz * 0.137) * 40.0;
	// Wide lights through the crown: the chord with a softer direction and core (sky_fit.py).
	vec2 low_sun = normalize(sun_glint.xz + vec2(1e-4, 0.0)) * 0.985;
	float level = dot(path.xz, low_sun);
	vec4 s = vec4(0.53 * path.y, SIDE_K * (vec2(level, -level) + 0.174 * path.y), -0.38 * path.y);
	vec4 core = vec4(0.95, SIDE_M, SIDE_M, 0.72) * path.w;
	v_sky = s + sqrt(s * s + core * core);
	v_path = vec4(mat3(VIEW_MATRIX) * path.xyz, path.w);
	vec3 inner = max(crown_paint * v_tint * light_tint - skin_sheen, vec3(0.0));
	v_leaf = min(inner * (1.0 + leaf_passing(inner, leaf_thickness)), vec3(0.98));
	// The sky already comes from everywhere: a leaf that stops it hands part of it on, so it goes
	// deeper than the sun, by the decay of the scattered light of path_glow. In one tone, that of
	// the strongest channel: the violet of the depths must not turn green.
	float handed_on = max(v_leaf.r, max(v_leaf.g, v_leaf.b));
	v_sky = exp(-v_sky * sqrt(1.0 - 0.9 * handed_on));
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
	// The leaf inside the card. Directions of +U and +V on the card, from how the UV runs on screen.
	vec4 turned = texture(relief_tex, UV);
	vec3 qx = cross(py, wide);
	vec3 qy = cross(wide, px);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	vec3 along = qx * ux.x + qy * uy.x;
	vec3 up = qx * ux.y + qy * uy.y;
	vec2 tilt = turned.rg * 2.0 - 1.0;
	vec3 lean = (along * tilt.x + up * tilt.y)
			* inversesqrt(max(max(dot(along, along), dot(up, up)), 1e-20));
	f_leaf = normalize((FRONT_FACING ? face : -face) + lean);
	// Godot turns the normal of back faces: the clump normal is right on both sides.
	NORMAL = normalize((FRONT_FACING ? NORMAL : -NORMAL) + lean * relief);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	f_through = per_albedo(through, ALBEDO);
	f_view = VIEW;
	// Leaves smaller than a few pixels are no longer told apart: only the shafts are left.
	f_number = ray_number(v_shaft, fract(turned.b + v_tone * 7.0),
			leaf_break * (1.0 - smoothstep(3.6, 5.2, mip)));

	// Sky. A leaf shows the light that falls on the side we see, and lets through the light that
	// falls on the other: `front` is how much of each piece of sky is on our side.
	mat3 to_view = mat3(VIEW_MATRIX);
	float n_up = dot(NORMAL, to_view[1]);
	float n_sun = dot(NORMAL, normalize(to_view * vec3(sun_glint.x, 1e-3, sun_glint.z)));
	vec4 front = 0.5 + 0.5 * vec4(n_up, n_sun, -n_sun, -n_up);
	// Through the leaf, and through the two or three painted behind it on the same spray, which are
	// thinner than a voxel of the field: exp(-0.8).
	vec3 pass = f_through / light_tint * 0.45;
	vec4 piece = v_sky * vec4(0.30, 0.20, 0.20, 0.30) * sky_gain;
	vec3 sky = piece.x * sky_zenith * mix(pass, vec3(1.0), front.x)
			+ piece.y * sky_sunward * mix(pass, vec3(1.0), front.y)
			+ piece.z * sky_farside * mix(pass, vec3(1.0), front.z)
			+ piece.w * sky_ground * mix(pass, vec3(1.0), front.w);
	vec3 mean = 0.30 * sky_zenith + 0.20 * (sky_sunward + sky_farside) + 0.30 * sky_ground;
	if (path_range > 0.0) {
		IRRADIANCE = vec4(sky, 1.0);
		f_sky = sky / max(dot(mean, LUMA), 1e-4);
	} else {
		IRRADIANCE = vec4(mean * mix(0.70, 1.0, open_part), 1.0);
		f_sky = mean / max(dot(mean, LUMA), 1e-4);
	}
	// The sun is asked for past the crown: other trees, houses and hills are all it can find there.
	LIGHT_VERTEX = VERTEX + v_past;
}

void light() {
	float day = LIGHT_IS_DIRECTIONAL ? v_day : 0.0;
	vec2 chord = path_chord(v_path, LIGHT);
	vec4 crown = path_glow(chord, v_leaf);
	// Lit where the share of the sun that gets through is above the number of the ray. The step is
	// narrower near 0 and 1, so that its mean over all rays is exactly the share.
	float share = mix(1.0, crown.x, day);
	float soft = clamp(2.0 * min(share, 1.0 - share), 1e-3, 0.2);
	float beam = clamp((share - f_number) / soft + 0.5, 0.0, 1.0) * ATTENUATION;

	float facing = dot(NORMAL, LIGHT);
	float lit = clamp(facing * 0.62 + 0.38, 0.0, 1.0) * mix(0.18, 1.0, beam);
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	// The shadow tone stands for the light of the sky: as much as the leaf sees, and its hue.
	float seen = dot(f_sky, LUMA);
	vec3 from_sky = mix(LIGHT_COLOR, f_sky / max(seen, 1e-4) * dot(LIGHT_COLOR, LUMA), fill_hue * day);
	from_sky *= shadow_tint * mix(1.0, seen, fill_share * mix(0.4, 1.0, v_day));
	vec3 tone = mix(from_sky, LIGHT_COLOR * mid_tint, t1);
	tone = mix(tone, LIGHT_COLOR * light_tint, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);

	// Sun through the leaf: lit from behind when the sun and the eye are on opposite sides of it.
	// Leaves too small to be told apart: the mean over all turns, ((1 + x) / 2)^1.65 (Ross).
	float mean_leaf = pow(clamp(0.5 - 0.5 * dot(f_view, LIGHT), 0.0, 1.0), 1.65);
	float full = (band_high + band_softness - 0.38) / 0.62;
	float behind = clamp(-dot(f_leaf, LIGHT) * sign(dot(f_leaf, f_view)) / full, 0.0, 1.0);
	vec3 passed = f_through * beam * mix(mean_leaf, behind, leaf_share);
	// The light tone is the sunlit side of a leaf: where it shows, the other side is not seen.
	passed *= 1.0 - t2;
	// Sun that met other leaves before: it comes from everywhere and shows on both sides.
	passed += crown.yzw * day * ATTENUATION * (light_tint + f_through) * (1.0 - t2);
	// Under the moon the eye sees shapes and no colours: a green lamp in the night is wrong.
	float colours = smoothstep(moon_light, moon_light * 2.0, dot(LIGHT_COLOR, LUMA) / PI);
	passed = mix(vec3(dot(passed, LUMA) * 0.6), passed, colours);
	DIFFUSE_LIGHT += (tone * reach + LIGHT_COLOR * passed) * (1.0 / PI);
}
