// Expanding painted ring on a water surface (src/vfx/water_ripple.tscn).
// Drawn on a horizontal PlaneMesh; WaterRipple drives `progress` (0..1) and `fade`.
// A main ring plus a fainter inner ring, both with a soft painted edge.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

uniform vec3 ring_color : source_color = vec3(0.9, 0.94, 0.92);
// 0 = just spawned, 1 = ring at the edge of the plane.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
// Overall opacity, driven by the script.
uniform float fade : hint_range(0.0, 1.0) = 1.0;
// Ring thickness in plane-radius units.
uniform float ring_width : hint_range(0.005, 0.3) = 0.06;
uniform float inner_ring_strength : hint_range(0.0, 1.0) = 0.45;
// Radius of the inner ring relative to the main one.
uniform float inner_ring_ratio : hint_range(0.0, 1.0) = 0.6;

float ring(float d, float r, float w) {
	return 1.0 - smoothstep(w * 0.4, w, abs(d - r));
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float r = mix(0.08, 0.95, progress);
	float a = ring(d, r, ring_width);
	a = max(a, ring(d, r * inner_ring_ratio, ring_width * 0.8) * inner_ring_strength);
	a *= step(d, 1.0);
	ALBEDO = ring_color;
	ALPHA = a * fade;
}
