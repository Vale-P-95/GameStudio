// Bark of the trees built by tools/blender/trees/make_tree.py: painted plates, moss and earth
// near the ground, and a thin sepia line where the trunk turns away from the eye, in place of
// a second mesh for the outline.
// Vertex colour: R = sway, G = openness, B = height on the trunk (0 ground, 1 at 1.2 m),
// A = 1 where the bark has its own width, 0 where it is stretched four times.
// Alpha of bark_tex: height, 0 at the bottom of a furrow, 1 on the crests (tools/art/bark).
shader_type spatial;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/own_shape.gdshaderinc"

group_uniforms surface;
uniform sampler2D bark_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_depth : hint_range(0.0, 2.0) = 1.0;
instance uniform vec3 bark_tint : source_color = vec3(1.0);
// Dead wood: what is left of the red, green and blue of the living bark.
uniform vec3 weathering = vec3(1.0);
uniform vec3 moss_color : source_color = vec3(0.46, 0.47, 0.22);
uniform float moss_amount : hint_range(0.0, 1.0) = 0.45;
// How far the moss climbs on the foot, as a share of the mossy height, and the size of a tuft (m).
uniform float moss_reach : hint_range(0.0, 1.5) = 0.55;
uniform float moss_metres = 0.6;
// 0 = an even coat, 1 = moss only in patches of about `patch_metres`.
uniform float moss_patches : hint_range(0.0, 1.0) = 0.0;
uniform float patch_metres = 1.6;
// Pale crusts scattered on the trunk.
uniform vec3 lichen_color : source_color = vec3(0.66, 0.68, 0.55);
uniform float lichen_amount : hint_range(0.0, 1.0) = 0.0;

// Cushions of moss with a body (tools/art/bark): slope in RG, height in B, tips in A.
// Copies on one width of the bark, a whole number; 0 keeps the painted moss.
uniform sampler2D moss_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float moss_repeat = 0.0;

// Frost or salt blown on the trunk from one side (world direction): it holds on the crests.
uniform vec3 rime_color : source_color = vec3(0.88, 0.92, 0.95);
uniform float rime_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 rime_from = vec3(-0.75, 0.35, 0.55);
// Old bark that splits at the foot of a trunk still smooth above; reach as a share of 1.2 m.
uniform sampler2D foot_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D foot_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float foot_reach : hint_range(0.0, 1.5) = 0.0;
uniform float foot_scale = 1.0;
uniform vec3 foot_tint : source_color = vec3(1.0);

// Earth, or snow, heaped against the foot and between the roots: how high it climbs (m), with a
// ragged edge. Earth leaves the backs of the roots bare (soil_lies 0), snow lies on them (1).
uniform vec3 soil_color : source_color = vec3(0.33, 0.25, 0.17);
uniform float soil_reach : hint_range(0.0, 0.5) = 0.08;
uniform float soil_lies : hint_range(0.0, 1.0) = 0.0;

// How much a trunk turns cool and dark towards its sides: in the haze, or in full shade, the light
// alone leaves a bole as flat as a board.
uniform float roundness : hint_range(0.0, 1.0) = 0.8;
// The bole inside a crown stands in its shade: from which share of the height; 1 = nowhere.
uniform float crown_from : hint_range(0.0, 1.0) = 1.0;

group_uniforms ink;
uniform vec3 ink_color : source_color = vec3(0.29, 0.188, 0.129);
uniform float ink_width : hint_range(0.0, 0.6) = 0.2;
// Greatest width of the line in pixels, so a wide flat face does not turn all brown; 0 = no limit.
uniform float ink_pixels : hint_range(0.0, 12.0) = 0.0;

group_uniforms wind;
uniform float sway_amplitude = 0.22;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.56, 0.53, 0.76);
uniform vec3 mid_tint : source_color = vec3(1.0, 0.96, 0.90);
uniform vec3 light_tint = vec3(1.42, 1.28, 1.02);
uniform float band_low : hint_range(0.0, 1.0) = 0.16;
uniform float band_high : hint_range(0.0, 1.0) = 0.58;
uniform float band_softness : hint_range(0.001, 0.3) = 0.12;

varying vec3 v_world;
varying vec3 v_up;
varying float v_deep;

void vertex() {
	v_deep = own_shape.w == 0.0 ? 0.0 : smoothstep(crown_from, crown_from + 0.14, VERTEX.y / abs(own_shape.w));
	VERTEX = own_figure(VERTEX, MODEL_MATRIX);
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_up = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	vec3 offset = wind_offset(MODEL_MATRIX[3].xyz, v_world, COLOR.r, sway_amplitude, TIME);
	VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
}

float tuft_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(wind_hash(i), wind_hash(i + vec2(1.0, 0.0)), f.x),
		mix(wind_hash(i + vec2(0.0, 1.0)), wind_hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	// On the flare the plates repeat instead of stretching: two whole numbers of them, blended.
	float stretch = 1.0 + 3.0 * (1.0 - COLOR.a);
	float few = floor(stretch + 0.01);
	float more = smoothstep(0.3, 0.7, stretch - few);
	vec2 near_x = dFdx(UV);
	vec2 near_y = dFdy(UV);
	vec2 low = vec2(few, 1.0);
	vec4 coat = textureGrad(bark_tex, UV * low, near_x * low, near_y * low);
	vec3 bump = textureGrad(bark_normal, UV * low, near_x * low, near_y * low).rgb;
	if (more > 0.0) {
		vec2 high = vec2(few + 1.0, 1.0);
		coat = mix(coat, textureGrad(bark_tex, UV * high, near_x * high, near_y * high), more);
		bump = mix(bump, textureGrad(bark_normal, UV * high, near_x * high, near_y * high).rgb, more);
	}
	vec3 paint = coat.rgb * bark_tint * weathering;
	vec2 skin = vec2(v_world.x + v_world.z * 0.7, v_world.y * 0.8 + v_world.z * 0.35) / moss_metres;
	float tufts = tuft_noise(skin) * 0.6 + tuft_noise(skin * 2.9 + 7.0) * 0.4;
	if (foot_reach > 0.0) {
		vec2 step_low = low * foot_scale;
		vec4 old = textureGrad(foot_tex, UV * step_low, near_x * step_low, near_y * step_low);
		// Sepia at the bottom of the splits, never black on the pale skin.
		old.rgb += (1.0 - old.a) * vec3(0.070, 0.040, 0.022);
		float split = foot_reach * (0.4 + 1.2 * tufts) - COLOR.b + (0.5 - old.a) * 0.5;
		split = smoothstep(-0.12, 0.12, split);
		paint = mix(paint, old.rgb * foot_tint * bark_tint * weathering, split);
		vec3 rough = textureGrad(foot_normal, UV * step_low, near_x * step_low, near_y * step_low).rgb;
		bump = mix(bump, rough, split);
		coat.a = mix(coat.a, old.a, split);
	}
	// Damp gathers in the furrows: moss starts there and leaves the crests bare.
	float furrow = 1.0 - coat.a;
	float luma = dot(paint, vec3(0.3, 0.6, 0.1));
	// Moss sits on the upper side of the limbs and climbs the foot of the trunk.
	// Near the eye the cushion is made of tips: a ragged edge, dark where it meets the bark.
	float near = 1.0 - smoothstep(14.0, 30.0, length(VERTEX));
	float nap = 0.5;
	if (near > 0.0) {
		nap = mix(0.5, tuft_noise(skin * 9.0) * 0.55 + tuft_noise(skin * 23.0 + 5.0) * 0.45, near);
	}
	float cover = moss_reach * (0.35 + 1.3 * tufts) - COLOR.b + (nap - 0.5) * 0.30 + furrow * 0.35;
	float climb = smoothstep(mix(-0.40, -0.03, near), mix(0.35, 0.11, near), cover);
	float above = v_up.y + (tufts - 0.5) * 0.9 + (nap - 0.5) * 0.4 + furrow * 0.25;
	float moss = max(smoothstep(mix(0.35, 0.50, near), mix(0.8, 0.64, near), above) * 0.8, climb);
	float patch_at = tuft_noise(skin * moss_metres / patch_metres + 3.0) * 0.7 + tufts * 0.3;
	moss *= mix(1.0, smoothstep(0.46, 0.60, patch_at), moss_patches);
	// Crusts with a ragged edge: each layer of noise is turned, or its grid shows as squares.
	vec2 turned = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * skin;
	float crust = tuft_noise(turned * 1.1 + 31.0) * 0.42 + tuft_noise(skin * 3.1) * 0.33;
	crust += tuft_noise(turned.yx * 8.3 + 11.0) * 0.25;
	float lichen = smoothstep(0.60, 0.68, crust);
	paint = mix(paint, lichen_color * (0.7 + luma), lichen * lichen_amount);
	if (moss_repeat > 0.5) {
		// Cushions grow from the furrows outwards and stand on the bark with a dark foot.
		float grown = moss * moss_amount;
		if (grown > 0.01) {
			vec2 bed = low * vec2(1.0, 2.0) * moss_repeat;
			vec4 pad = textureGrad(moss_tex, UV * bed, near_x * bed, near_y * bed);
			float stand = pad.b * 0.50 + furrow * 0.60 + grown - 1.0;
			float held = smoothstep(0.0, 0.25, grown);
			float on = smoothstep(0.0, 0.10, stand) * held;
			paint *= 1.0 - 0.45 * smoothstep(-0.16, 0.0, stand) * held;
			vec3 green = moss_color * (0.62 + 0.45 * pad.b) * (0.55 + 0.90 * pad.a);
			green = mix(green, green * vec3(1.32, 1.16, 0.72), pad.a * tufts);
			paint = mix(paint, green, on);
			bump = mix(bump, vec3(pad.rg, 1.0), on);
		}
	} else {
		float cushion = moss * moss_amount;
		vec3 green = moss_color * mix(0.5 + luma * 1.2 + tufts * 0.4, 0.34 + luma * 0.6 + tufts * 0.4 + nap * 0.8, near);
		green *= 1.0 - 0.45 * near * (1.0 - smoothstep(0.35, 0.95, moss));
		paint = mix(paint, green, cushion);
		vec2 tips = vec2(nap, tuft_noise(skin * 9.0 + 31.0)) - 0.5;
		bump = mix(bump, vec3(0.5 + tips * 0.9, 1.0), cushion * near);
	}
	if (rime_amount > 0.0) {
		float facing = dot(v_up, normalize(rime_from));
		float held = facing * 0.75 + coat.a * 0.45 + (crust - 0.5) * 0.8 + (nap - 0.5) * 0.25;
		float rime = smoothstep(0.56, 0.86, held) * rime_amount;
		paint = mix(paint, rime_color * (0.78 + 0.28 * coat.a), rime);
	}
	float heaped = COLOR.b * 1.2 - soil_reach * (0.15 + 1.5 * tufts) + (nap - 0.5) * 0.07;
	heaped += max(v_up.y, 0.0) * mix(0.10, -0.12, soil_lies);
	// Logs, boughs and loose roots have no foot: their height on the trunk is zero from end to end.
	float soil = own_shape.w == 0.0 ? 0.0 : 1.0 - smoothstep(-0.015, 0.03, heaped);
	paint = mix(paint, soil_color * (0.7 + 0.6 * nap), soil);
	bump = mix(bump, vec3(0.5, 0.5, 1.0), soil * 0.7);
	paint *= 1.0 - v_deep * vec3(0.58, 0.50, 0.42);
	paint *= mix(0.62, 1.0, COLOR.g) * mix(0.72, 1.0, smoothstep(0.0, 0.22, COLOR.b));
	// Where a root melts into the trunk the smooth normal can turn well away from the eye on a face
	// still in sight: that is the hollow of the joint, not an edge, and the line must not fill it.
	float rim = min(abs(dot(normalize(NORMAL), VIEW)), 1.0);
	float turned_away = own_shape.w == 0.0 ? 0.0 : (1.0 - smoothstep(0.10, 0.85, rim)) * roundness;
	paint *= 1.0 - turned_away * vec3(0.55, 0.48, 0.34);
	// The line keeps about the same width on screen near and far.
	float line_width = ink_width + clamp(fwidth(rim) * 1.2, 0.0, 0.35);
	if (ink_pixels > 0.0) {
		line_width = max(min(line_width, fwidth(rim) * ink_pixels), 0.0001);
	}
	paint = mix(ink_color, paint, smoothstep(line_width * 0.55, line_width, rim));
	ALBEDO = clamp(paint, 0.0, 1.0);
	NORMAL_MAP = bump;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.85 + 0.15, 0.0, 1.0) * seen;
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
