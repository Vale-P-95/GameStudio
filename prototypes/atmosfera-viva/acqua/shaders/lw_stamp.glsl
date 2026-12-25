// PROTOTYPE - NOT FOR PRODUCTION
// Living water, stamp kernel: one small dispatch per body or raindrop, over its bounding box
// only. A body is a capsule; it pushes water by the change of its footprint since the last
// step, so one standing still makes no waves and a moving one makes bow wave and wake.
#[compute]
#version 450

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(rgba16f, set = 0, binding = 0) uniform restrict image2D wave;
layout(rg16f, set = 0, binding = 1) uniform restrict image2D flow;

layout(push_constant, std430) uniform Params {
	ivec4 corner; // xy: first texel of the box.
	vec4 now_seg; // capsule axis now: a.xz, b.xz, metres from the window origin.
	vec4 old_seg; // capsule axis at the previous step.
	vec4 shape; // radius, displacement (m), foam added, height impulse (m).
	vec4 motion; // body velocity xz, texel size, drift gain.
}
pc;

float footprint(vec2 at, vec4 seg, float radius) {
	vec2 a = seg.xy;
	vec2 ab = seg.zw - a;
	float t = clamp(dot(at - a, ab) / max(dot(ab, ab), 1e-6), 0.0, 1.0);
	return 1.0 - smoothstep(radius * 0.35, radius, length(at - a - ab * t));
}

void main() {
	ivec2 p = pc.corner.xy + ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = imageSize(wave);
	if (any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, size))) {
		return;
	}
	vec2 at = (vec2(p) + 0.5) * pc.motion.z;
	float here = footprint(at, pc.now_seg, pc.shape.x);
	float before = footprint(at, pc.old_seg, pc.shape.x);
	if (here <= 0.0 && before <= 0.0) {
		return;
	}
	vec4 state = imageLoad(wave, p);
	state.r -= (here - before) * pc.shape.y + here * pc.shape.w;
	// Foam is torn off along the rim of the body, not under it.
	float rim = here * (1.0 - here) * 4.0;
	state.b = clamp(state.b + rim * pc.shape.z, 0.0, 1.0);
	imageStore(wave, p, state);
	vec2 drift = imageLoad(flow, p).rg;
	drift = mix(drift, pc.motion.xy * pc.motion.w, here * 0.35);
	imageStore(flow, p, vec4(drift, 0.0, 0.0));
}
