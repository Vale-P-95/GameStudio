// One spilled tear on the ground: a bright bead that sinks into a damp spot and dries.
// INSTANCE_CUSTOM.x is the moment it fell, `now` the clock of the trail.
shader_type spatial;
render_mode blend_mix, depth_draw_never, specular_schlick_ggx, shadows_disabled;

uniform float now = 0.0;
uniform float lifetime = 40.0;

varying float age;

void vertex() {
	age = clamp((now - INSTANCE_CUSTOM.x) / lifetime, 0.0, 1.0);
	VERTEX *= smoothstep(0.0, 0.004, age);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p) + 0.1 * sin(atan(p.y, p.x) * 3.0 + 1.0);
	float bead = (1.0 - smoothstep(0.5, 0.58, r)) * (1.0 - smoothstep(0.55, 0.9, age));
	float damp = 1.0 - smoothstep(0.6, 0.95, r);
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(p.x, 0.0, p.y, 0.0)).xyz * bead * 0.7);
	ALBEDO = mix(vec3(0.05, 0.05, 0.045), vec3(0.3, 0.36, 0.38), bead);
	ALPHA = max(bead * 0.7, damp * 0.35) * (1.0 - smoothstep(0.8, 1.0, age));
	ROUGHNESS = mix(0.5, 0.03, bead);
	SPECULAR = 0.8;
}
