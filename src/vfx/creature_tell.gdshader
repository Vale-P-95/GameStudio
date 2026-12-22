// Attack tell: a glow along the outline of the creature. A flat wash over the
// whole body hid the model and read as a rendering fault.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0, 0.97, 0.85, 0.0);
uniform float edge_power = 2.0;

void fragment() {
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), edge_power);
	ALBEDO = tint.rgb;
	ALPHA = tint.a * edge;
}
