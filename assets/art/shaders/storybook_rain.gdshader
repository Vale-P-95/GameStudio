// One streak of rain: thin, soft at both ends, leaning with its fall.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 rain_color : source_color = vec4(0.82, 0.87, 0.95, 0.45);
// A drop that falls right in front of the lens would draw a white bar across the screen.
uniform vec2 near_fade = vec2(0.9, 2.6);

varying float far_enough;

void vertex() {
	// Keep the streak along its own axis and turn only its face toward the camera.
	vec3 axis = normalize(MODEL_MATRIX[1].xyz);
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);
	far_enough = smoothstep(near_fade.x, near_fade.y, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
	vec3 side = normalize(cross(axis, to_eye));
	vec3 world = MODEL_MATRIX[3].xyz + side * VERTEX.x + axis * VERTEX.y;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	ALBEDO = rain_color.rgb;
	ALPHA = rain_color.a * sin(UV.y * PI) * far_enough;
}
