// Attack tell: a glow along the outline of the creature that gathers through
// the windup (`charge`), and the short flash of a blow (`flash`). A flat wash
// over the whole body hid the model and read as a rendering fault, so the
// steady tell stays on the rim.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0, 0.97, 0.85, 0.0);
uniform float edge_power = 3.5;
uniform float charge : hint_range(0.0, 1.0) = 0.0;
uniform float flash : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float power = mix(edge_power + 1.5, edge_power - 1.6, charge);
	float edge = pow(1.0 - facing, power);
	float pulse = 1.0 + 0.25 * charge * sin(TIME * mix(10.0, 34.0, charge));
	float tell = tint.a * edge * mix(0.6, 1.0, charge) * pulse;
	float hit = flash * (0.22 + 0.6 * pow(1.0 - facing, 1.5));
	ALBEDO = mix(tint.rgb, vec3(1.0, 0.95, 0.82), clamp(hit / max(hit + tell, 0.001), 0.0, 1.0));
	ALPHA = clamp(tell + hit, 0.0, 1.0);
}
