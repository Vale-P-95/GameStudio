// Vertex wind for grass, foliage and tree crowns, in the storybook house style.
// Sway is weighted by local height (or by vertex colour red when use_vertex_color is on), so
// the base of a blade or a trunk stays put. A slow world-space gust noise rolls across the
// field along the wind direction; a small per-vertex flutter keeps leaves alive.
// Shading follows storybook_world.gdshader: soft three-tone ramp, cool shadows, warm lights.
// With wind_strength and flutter_strength at 0 it is a static painted material (showcase ground).
// Cost: vertex only (one 2D value noise + two sines); fragment has one 3D value noise.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

group_uniforms surface;
uniform vec3 base_color : source_color = vec3(0.24, 0.36, 0.2);
uniform vec3 tip_color : source_color = vec3(0.62, 0.72, 0.38);
uniform float pigment_variation : hint_range(0.0, 0.5) = 0.1;
uniform float pigment_scale : hint_range(0.1, 8.0) = 1.6;

// How much the instance colour (MultiMesh) tints the plant: 0 ignores it.
uniform float instance_tint : hint_range(0.0, 1.0) = 0.0;

group_uniforms wind;
// Horizontal direction the wind blows toward (world XZ, normalised in the shader).
uniform vec2 wind_direction = vec2(1.0, 0.35); // unused: see wind.gdshaderinc
// Maximum displacement at full weight (m).
uniform float wind_strength : hint_range(0.0, 2.0) = 0.18;
// Base sway frequency (rad/s).
uniform float wind_speed : hint_range(0.0, 10.0) = 1.6;
// Size of the gust pattern on the ground: larger = broader gusts (m).
uniform float gust_scale : hint_range(0.5, 50.0) = 7.0;
// How fast the gust pattern travels along the wind direction (m/s).
uniform float gust_speed : hint_range(0.0, 10.0) = 1.4;
// Extra push added by a full gust, as a multiple of wind_strength.
uniform float gust_strength : hint_range(0.0, 4.0) = 1.2;
// Small high-frequency jitter for leaves (m at full weight).
uniform float flutter_strength : hint_range(0.0, 0.2) = 0.015;
uniform float flutter_speed : hint_range(0.0, 30.0) = 9.0;

group_uniforms weight;
// When on, weight comes from vertex colour red (painted in Blender); else from local height.
uniform bool use_vertex_color = false;
// Local Y where the sway starts and where it reaches full weight.
uniform float height_min = 0.0;
uniform float height_max = 1.0;
// Curve of the weight: >1 keeps the lower part stiffer.
uniform float stiffness : hint_range(0.5, 4.0) = 1.6;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.64, 0.62, 0.84);
uniform vec3 mid_tint : source_color = vec3(1.0, 0.97, 0.94);
uniform vec3 light_tint : source_color = vec3(1.12, 1.05, 0.92);
uniform float band_low : hint_range(0.0, 1.0) = 0.12;
uniform float band_high : hint_range(0.0, 1.0) = 0.55;
uniform float band_softness : hint_range(0.001, 0.3) = 0.08;

varying float v_weight;
varying vec3 v_world;
varying vec3 v_tint;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash12(i);
	float b = hash12(i + vec2(1.0, 0.0));
	float c = hash12(i + vec2(0.0, 1.0));
	float d = hash12(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float noise3(vec3 p) {
	return mix(noise2(p.xz + floor(p.y) * 17.0), noise2(p.xz + floor(p.y + 1.0) * 17.0), smoothstep(0.0, 1.0, fract(p.y)));
}

void vertex() {
	float w;
	if (use_vertex_color) {
		w = COLOR.r;
	} else {
		w = clamp((VERTEX.y - height_min) / max(height_max - height_min, 0.001), 0.0, 1.0);
	}
	w = pow(w, stiffness);
	v_weight = w;
	v_tint = mix(vec3(1.0), COLOR.rgb, instance_tint);

	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 origin = MODEL_MATRIX[3].xyz;
	// The shared wind (WindField) steers and scales every swaying surface.
	vec2 dir = normalize(wind_field.xy + vec2(0.0001));

	// Gusts: noise sampled in world space, scrolling along the wind.
	float gust = noise2((origin.xz - dir * TIME * gust_speed) / gust_scale);
	gust = smoothstep(0.35, 0.9, gust);
	// Sway: each plant gets its own phase from its world position.
	float phase = dot(origin.xz, vec2(0.37, 0.61)) + hash12(floor(origin.xz * 3.0)) * 6.283;
	float sway = sin(TIME * wind_speed + phase) * 0.6 + sin(TIME * wind_speed * 2.3 + phase * 1.7) * 0.25;

	float push = wind_strength * wind_field.z * (0.35 + sway * 0.5 + gust * gust_strength);
	vec3 offset = vec3(dir.x, 0.0, dir.y) * push * w;
	// Flutter: per-vertex, so leaves on one crown do not move as a block.
	float fl = sin(TIME * flutter_speed + dot(world, vec3(4.1, 3.3, 5.7)));
	offset += vec3(fl, fl * 0.5, -fl) * flutter_strength * w;
	// Drop the tip a little when pushed, so blades bend instead of stretching.
	offset.y -= push * push * w * 0.5;

	VERTEX += inverse(mat3(MODEL_MATRIX)) * offset;
	v_world = world + offset;
}

void fragment() {
	vec3 col = mix(base_color, tip_color, v_weight) * v_tint;
	float pig = noise3(v_world * pigment_scale) - 0.5;
	col *= 1.0 + pig * pigment_variation * 2.0;
	ALBEDO = clamp(col, 0.0, 1.0);
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	SPECULAR = 0.0;
}

void light() {
	// Wrap a little so thin foliage is not black on its back face.
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.75 + 0.25, 0.0, 1.0) * seen;
	float t1 = smoothstep(band_low - band_softness, band_low + band_softness, lit);
	float t2 = smoothstep(band_high - band_softness, band_high + band_softness, lit);
	vec3 tone = mix(shadow_tint, mid_tint, t1);
	tone = mix(tone, light_tint, t2);
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	// Point and spot lights fade the whole ramp with distance, so the shadow tint does not
	// spill as a hard-edged patch outside their range (the sun keeps the full ramp).
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
