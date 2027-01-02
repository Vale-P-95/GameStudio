shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, shadows_disabled, specular_disabled;
// Grains and crumbs of sand in the air: small round cards, cut and not blended, so that they need no
// order and cost little. COLOR is their tone.

varying float turn;

void vertex() {
	turn = float(INSTANCE_ID % 97) * 0.65;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float round_it = 0.72 + 0.22 * sin(atan(p.y, p.x) * 3.0 + turn) + 0.06 * sin(atan(p.y, p.x) * 7.0 + turn * 2.0);
	if (length(p) > round_it) {
		discard;
	}
	// Lit as the ball it stands for.
	NORMAL = normalize(vec3(p.x, -p.y, 0.8) * 0.6 + mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 1.0;
}
