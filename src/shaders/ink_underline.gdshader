// The kit's painted underline on a body part, drawn from left to right.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, shadows_disabled, fog_disabled;

uniform sampler2D stroke : source_color, filter_linear_mipmap;
uniform float reveal : hint_range(0.0, 1.0) = 1.0;

void vertex() {
	// Faces the camera.
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1],
			INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	if (UV.x > reveal) {
		discard;
	}
	vec4 paint = texture(stroke, UV);
	ALBEDO = paint.rgb;
	ALPHA = paint.a;
}
