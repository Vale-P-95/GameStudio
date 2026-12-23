// The instant of contact: a short brush slash across a hot core, drawn on a
// quad that faces the camera. `age` runs 0 to 1 over the life of the mark.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, shadows_disabled, cull_disabled;

uniform vec4 tint : source_color = vec4(1.0, 0.8, 0.36, 1.0);
uniform vec4 ink : source_color = vec4(0.14, 0.09, 0.05, 1.0);
uniform float age = 0.0;
uniform float angle = 0.0;
uniform float rays = 1.0;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		INV_VIEW_MATRIX[0] * length(MODEL_MATRIX[0].xyz),
		INV_VIEW_MATRIX[1] * length(MODEL_MATRIX[1].xyz),
		INV_VIEW_MATRIX[2] * length(MODEL_MATRIX[2].xyz),
		MODEL_MATRIX[3]);
}

// A tapered stroke along the x axis.
float stroke(vec2 p, float reach, float width) {
	float taper = 1.0 - clamp(abs(p.x) / reach, 0.0, 1.0);
	float inside = step(abs(p.x), reach);
	return inside * (1.0 - smoothstep(width * taper * 0.55, width * taper + 0.004, abs(p.y)));
}

void fragment() {
	vec2 p = UV - 0.5;
	float c = cos(angle);
	float s = sin(angle);
	p = vec2(c * p.x + s * p.y, -s * p.x + c * p.y);
	float grow = 1.0 - pow(1.0 - age, 3.0);
	// The main stroke curves like a flick of the brush.
	vec2 bent = vec2(p.x, p.y - p.x * p.x * 0.55 * rays);
	float thin = 1.0 - smoothstep(0.35, 1.0, age);
	float main_line = stroke(bent, 0.24 + 0.26 * grow, 0.075 * thin);
	vec2 q = vec2(p.x * 0.5 - p.y * 0.866, p.x * 0.866 + p.y * 0.5);
	vec2 r = vec2(p.x * -0.5 - p.y * 0.866, p.x * 0.866 - p.y * 0.5);
	float spokes = max(stroke(q, 0.16 + 0.2 * grow, 0.05 * thin),
			stroke(r, 0.13 + 0.18 * grow, 0.04 * thin)) * rays;
	float fresh = 1.0 - smoothstep(0.0, 0.55, age);
	float core = (1.0 - smoothstep(0.04, 0.15 + 0.06 * grow, length(p))) * fresh;
	float halo = pow(1.0 - clamp(length(p) * 2.0, 0.0, 1.0), 2.0) * 0.75 * fresh;
	float light = clamp(max(max(main_line, spokes), core), 0.0, 1.0);
	float rim = clamp(stroke(bent, 0.27 + 0.26 * grow, 0.11 * thin), 0.0, 1.0) * (1.0 - light);
	vec3 glow = mix(tint.rgb, vec3(1.0, 0.97, 0.9), core) * 1.15;
	float shade = step(0.01, rim) * (1.0 - light) * (1.0 - halo);
	ALBEDO = mix(glow, ink.rgb, shade);
	ALPHA = clamp(light + rim * 0.5 + halo, 0.0, 1.0) * (1.0 - smoothstep(0.7, 1.0, age));
}
