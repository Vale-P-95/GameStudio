#[compute]
#version 450

// The square of ground around the viewer that remembers what touches it. Every texel is a small
// patch of grass on a spring: bodies push it aside, gusts shake it, and it swings back.
// The square wraps around: walking changes which place a texel stands for, nothing is copied.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

// xy = lean of the blades (sine of the angle, along world x and z).
// zw = the lean they want to go back to: zero in untouched grass, along the track where trodden.
layout(set = 0, binding = 0, rgba16f) uniform restrict image2D lean_map;
layout(set = 0, binding = 1, rg16f) uniform restrict image2D speed_map;

struct Body {
	vec2 from;
	vec2 to;
	float radius;
	float weight; // how trodden the grass stays, 0..1
	float spare_0;
	float spare_1;
};

struct Gust {
	vec2 centre;
	float reach; // radius of the front now (m)
	float width;
	float force;
	float spare_0;
	float spare_1;
	float spare_2;
};

layout(set = 0, binding = 2, std430) restrict readonly buffer Touches {
	Body bodies[16];
	Gust gusts[8];
} touches;

layout(push_constant, std430) uniform Step {
	vec2 centre;
	vec2 centre_before;
	float span;
	float seconds;
	int body_count;
	int gust_count;
	float stiffness;
	float damping;
	float recovery; // seconds for trodden grass to stand up again
	int blank;
} now;

void main() {
	ivec2 side = imageSize(lean_map);
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(cell, side))) {
		return;
	}
	vec2 place = (vec2(cell) + 0.5) / vec2(side) * now.span;
	vec2 at = place + round((now.centre - place) / now.span) * now.span;
	vec4 state = imageLoad(lean_map, cell);
	vec2 speed = imageLoad(speed_map, cell).xy;
	vec2 at_before = place + round((now.centre_before - place) / now.span) * now.span;
	if (now.blank == 1 || distance(at, at_before) > 0.01) {
		state = vec4(0.0);
		speed = vec2(0.0);
	}
	vec2 lean = state.xy;
	vec2 trodden = state.zw;

	// Gusts: a ring that runs outwards and pushes away from its centre.
	vec2 push = vec2(0.0);
	for (int i = 0; i < now.gust_count; i++) {
		Gust g = touches.gusts[i];
		vec2 out_of = at - g.centre;
		float far = max(length(out_of), 0.001);
		float front = (far - g.reach) / g.width;
		push += out_of / far * g.force * exp(-front * front);
	}

	// The spring, in small steps so that a long frame does not blow it up. Trodden blades swing
	// around the lean they were left with, which straightens slowly.
	int steps = clamp(int(ceil(now.seconds / 0.008)), 1, 8);
	float h = min(now.seconds, 0.064) / float(steps);
	for (int i = 0; i < steps; i++) {
		speed += (push - (lean - trodden) * now.stiffness - speed * now.damping) * h;
		lean += speed * h;
	}
	trodden *= exp(-now.seconds / now.recovery);

	// Bodies: the grass leaves the place they cross, mostly sideways and a little forwards.
	for (int i = 0; i < now.body_count; i++) {
		Body b = touches.bodies[i];
		vec2 path = b.to - b.from;
		float along = clamp(dot(at - b.from, path) / max(dot(path, path), 1e-6), 0.0, 1.0);
		vec2 off = at - (b.from + path * along);
		float far = length(off);
		float inside = 1.0 - smoothstep(b.radius * 0.6, b.radius, far);
		if (inside <= 0.0) {
			continue;
		}
		vec2 away = far > 0.001 ? off / far : vec2(0.0);
		float walked = length(path);
		vec2 wanted;
		if (walked > 0.002) {
			// The blades lie along the way walked and open out at the sides. The back of the body
			// must not comb them the other way.
			vec2 forward = path / walked;
			vec2 side = away - forward * dot(away, forward);
			wanted = side * smoothstep(0.0, b.radius * 0.6, far) * 0.8 + forward * 0.75;
			wanted *= 0.95 / max(length(wanted), 0.75);
		} else {
			// Standing still: what is under the feet stays as it is, the rest is held aside.
			wanted = mix(lean, away * 0.9, smoothstep(b.radius * 0.2, b.radius * 0.6, far));
		}
		float hold = inside * step(length(lean), 1.0);
		speed = mix(speed, vec2(0.0), hold);
		lean = mix(lean, wanted, inside * (1.0 - exp(-now.seconds * 45.0)));
		trodden = mix(trodden, wanted * b.weight, inside * (1.0 - exp(-now.seconds * 45.0)));
	}

	float most = length(lean);
	if (most > 0.96) {
		lean *= 0.96 / most;
	}
	imageStore(lean_map, cell, vec4(lean, trodden));
	imageStore(speed_map, cell, vec4(speed, 0.0, 0.0));
}
