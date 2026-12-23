// The shaft of the dusk ray: an open cone drawn additively, gone at its edges, at both ends
// and next to the camera. On a CylinderMesh the side takes only the upper half of UV.y.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 tint : source_color = vec3(0.95, 0.85, 0.62);
uniform float intensity : hint_range(0.0, 1.0) = 0.2;
uniform sampler2D dust : filter_linear_mipmap, repeat_enable;

void fragment() {
	float down = clamp(UV.y * 2.0, 0.0, 1.0);
	float along = smoothstep(0.0, 0.35, down) * smoothstep(1.0, 0.45, down);
	float core = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 3.0);
	float streaks = texture(dust, vec2(UV.x * 2.0, TIME * 0.012)).r;
	float motes = texture(dust, vec2(UV.x * 3.0 - TIME * 0.006, down * 1.5 - TIME * 0.02)).g;
	float near = smoothstep(0.6, 3.0, -VERTEX.z);
	ALBEDO = tint * intensity * core * along * (0.35 + streaks * 0.8) * (0.7 + motes * 0.5) * near;
}
