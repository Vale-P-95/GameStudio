// Motion of the small animals, shared by their paint and their ink line. The model says in
// UV which part a vertex belongs to (x) and how far it is from that part's hinge (y):
// 1 wing, 2 tail, 3 head and neck, 4 front legs, 5 hind legs. INSTANCE_CUSTOM drives each
// animal: r wing beat, g phase, b legs and tail at work, a head down.

uniform float flap_speed = 20.0;
uniform float flap_angle = 0.9;
uniform float wing_hinge = 0.02;
uniform float tail_speed = 3.0;
uniform float tail_sway = 0.02;
uniform float stride = 0.04;
uniform float stride_speed = 14.0;
uniform float peck_drop = 0.05;

vec3 critter_move(vec3 vertex, vec2 rig, vec4 drive, float time) {
	float part = round(rig.x);
	float weight = rig.y;
	float phase = drive.g;
	if (part == 1.0) {
		float side = sign(vertex.x);
		float out_x = vertex.x - side * wing_hinge;
		float angle = sin(time * flap_speed + phase - weight * 0.9) * flap_angle * drive.r;
		vertex.x = side * wing_hinge + out_x * cos(angle);
		vertex.y += abs(out_x) * sin(angle);
	} else if (part == 2.0) {
		float wag = sin(time * tail_speed * (1.0 + drive.b) + phase - weight * 2.4);
		vertex.x += wag * tail_sway * weight * (0.5 + drive.b);
	} else if (part == 3.0) {
		vertex.y -= weight * drive.a * peck_drop;
		vertex.z -= weight * drive.a * peck_drop * 0.45;
	} else if (part >= 4.0) {
		float opposite = part == 4.0 ? 0.0 : 3.14159;
		float swing = sin(time * stride_speed + phase + opposite + step(0.0, vertex.x) * 0.6);
		vertex.z += swing * stride * weight * drive.b;
		vertex.y += max(swing, 0.0) * stride * 0.5 * weight * drive.b;
	}
	return vertex;
}
