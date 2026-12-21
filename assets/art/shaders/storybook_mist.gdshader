// Low mist card (design/art/stillmere-bibbia-visiva.md section 7: "keep a low band of mist
// on the lake"; Cedar Deep concept: mist on the forest floor). A soft noise shape that fades
// where it touches geometry and near the camera, so cards never show a hard edge.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 mist_color : source_color = vec3(0.79, 0.83, 0.81);
uniform float opacity : hint_range(0.0, 1.0) = 0.45;
uniform sampler2D mist_noise : filter_linear_mipmap, repeat_enable;
uniform float drift_speed = 0.01;
// Metres over which the card fades where it meets the ground or the water.
uniform float soft_distance = 2.5;
// Distance from the camera where the card starts to show (m), to keep overdraw low.
uniform float near_fade = 6.0;
uniform sampler2D depth_texture : hint_depth_texture, filter_linear;

void vertex() {
	// Turn around the Y axis toward the camera, keeping the card upright.
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0),
		vec4(0.0, 1.0, 0.0, 0.0),
		vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0),
		MODEL_MATRIX[3]
	);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
		vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
		vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
		vec4(0.0, 0.0, 0.0, 1.0)
	);
}

void fragment() {
	vec2 seed = MODEL_MATRIX[3].xz * 0.013;
	float n = texture(mist_noise, UV * vec2(0.6, 0.35) + seed + vec2(TIME * drift_speed, 0.0)).r;
	// QuadMesh UV.y is 0 at the top: thin at the top, thick toward the bottom, soft sides.
	float shape = smoothstep(0.0, 0.3, UV.x) * smoothstep(1.0, 0.7, UV.x);
	shape *= smoothstep(0.0, 0.7, UV.y) * smoothstep(1.0, 0.9, UV.y);
	float a = shape * smoothstep(0.2, 0.7, n);

	float raw = texture(depth_texture, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 view = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, raw) * 2.0 - 1.0, 1.0);
#else
	vec4 view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
#endif
	view.xyz /= view.w;
	a *= clamp((VERTEX.z - view.z) / soft_distance, 0.0, 1.0);
	a *= smoothstep(near_fade, near_fade * 2.5, -VERTEX.z);

	ALBEDO = mist_color;
	ALPHA = a * opacity;
}
