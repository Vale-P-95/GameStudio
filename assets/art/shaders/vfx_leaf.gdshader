// Falling leaf card for GPUParticles3D (src/vfx/falling_leaves.tscn).
// The leaf outline is drawn procedurally (no texture) and cut with alpha scissor, so the
// particles stay in the opaque pipeline and cast shadows. Each leaf tumbles around its own
// random axis in the vertex shader; colour is picked per particle between three tints.
shader_type spatial;
render_mode cull_disabled;

uniform vec3 color_a : source_color = vec3(0.8, 0.46, 0.16);
uniform vec3 color_b : source_color = vec3(0.66, 0.24, 0.12);
uniform vec3 color_c : source_color = vec3(0.7, 0.64, 0.24);
uniform vec3 vein_color : source_color = vec3(0.4, 0.2, 0.08);
// Half width of the leaf relative to the card (0..0.5).
uniform float leaf_width : hint_range(0.1, 0.5) = 0.34;
uniform float vein_width : hint_range(0.0, 0.1) = 0.025;
// Tumble speed range (rad/s); each leaf picks a value in between.
uniform float tumble_min = 1.5;
uniform float tumble_max = 4.0;
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.5;
// Metres from the camera within which a leaf shrinks away: close up it fills the view like a
// flat disc. 0 leaves every leaf alone.
uniform float near_hide = 0.0;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.64, 0.62, 0.84);
uniform vec3 light_tint : source_color = vec3(1.12, 1.05, 0.92);
uniform float band_mid : hint_range(0.0, 1.0) = 0.3;
uniform float band_softness : hint_range(0.001, 0.5) = 0.15;

varying vec3 v_color;

float hash11(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

mat3 axis_rotation(vec3 axis, float angle) {
	float s = sin(angle);
	float c = cos(angle);
	float oc = 1.0 - c;
	return mat3(
		vec3(oc * axis.x * axis.x + c, oc * axis.x * axis.y + axis.z * s, oc * axis.z * axis.x - axis.y * s),
		vec3(oc * axis.x * axis.y - axis.z * s, oc * axis.y * axis.y + c, oc * axis.y * axis.z + axis.x * s),
		vec3(oc * axis.z * axis.x + axis.y * s, oc * axis.y * axis.z - axis.x * s, oc * axis.z * axis.z + c)
	);
}

void vertex() {
	float id = float(INSTANCE_ID) + 1.0;
	vec3 axis = normalize(vec3(hash11(id) - 0.5, hash11(id + 7.0) * 0.6, hash11(id + 13.0) - 0.5) + vec3(0.001));
	float speed = mix(tumble_min, tumble_max, hash11(id + 29.0));
	mat3 rot = axis_rotation(axis, TIME * speed + hash11(id + 41.0) * 6.283);
	VERTEX = rot * VERTEX;
	if (near_hide > 0.0) {
		VERTEX *= smoothstep(near_hide * 0.5, near_hide, distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD));
	}
	NORMAL = rot * NORMAL;
	float pick = hash11(id + 57.0);
	v_color = pick < 0.4 ? color_a : (pick < 0.75 ? color_b : color_c);
}

void fragment() {
	// UV.y 0 = tip, 1 = stem. Pointed oval outline with a short stem.
	vec2 p = UV - vec2(0.5, 0.0);
	float t = clamp(UV.y / 0.85, 0.0, 1.0);
	float half_w = leaf_width * pow(sin(t * PI), 0.75);
	float body = step(abs(p.x), half_w) * step(UV.y, 0.85);
	float stem = step(abs(p.x), 0.025) * step(0.85, UV.y);
	float vein = 1.0 - smoothstep(0.0, vein_width, abs(p.x));
	vec3 col = mix(v_color, vein_color, vein * 0.6 * step(UV.y, 0.9));
	col *= 0.85 + 0.25 * (1.0 - t);
	ALBEDO = mix(col, vein_color, stem);
	ALPHA = max(body, stem);
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float lit = clamp(abs(dot(NORMAL, LIGHT)), 0.0, 1.0) * ATTENUATION;
	float t = smoothstep(band_mid - band_softness, band_mid + band_softness, lit);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * mix(shadow_tint, light_tint, t) * reach * (1.0 / PI);
}
