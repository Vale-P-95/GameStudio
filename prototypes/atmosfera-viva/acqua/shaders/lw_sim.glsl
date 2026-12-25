// PROTOTYPE - NOT FOR PRODUCTION
// Living water, step kernel: damped wave equation on a height field, shore and rock reflection
// from the bed map, shallow water slowdown, and foam born from agitation, carried and faded.
#[compute]
#version 450

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

// wave: r height (m), g vertical speed (m/s), b foam (0..1), a unused. flow: surface drift (m/s).
layout(rgba16f, set = 0, binding = 0) uniform restrict readonly image2D wave_in;
layout(rg16f, set = 0, binding = 1) uniform restrict readonly image2D flow_in;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2D wave_out;
layout(rg16f, set = 0, binding = 3) uniform restrict writeonly image2D flow_out;
// r: water depth in metres over the baked rectangle; 0 or less is dry (solid).
layout(set = 0, binding = 4) uniform sampler2D bed_map;

layout(push_constant, std430) uniform Params {
	ivec4 shift; // xy: texels the window moved since the last step.
	vec4 step_info; // dt, texel size, wave speed, damping per second.
	vec4 frame; // window origin xz (world), wind xz (m/s).
	vec4 bed_rect; // bed map origin xz, size xz (world).
	vec4 extra; // time, wind chop, foam lifetime (s), foam birth gain.
}
pc;

float depth_at(ivec2 p) {
	vec2 world = pc.frame.xy + (vec2(p) + 0.5) * pc.step_info.y;
	vec2 uv = (world - pc.bed_rect.xy) / pc.bed_rect.zw;
	if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
		return 10.0;
	}
	return textureLod(bed_map, uv, 0.0).r;
}

vec4 load_wave(ivec2 p) {
	if (any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, imageSize(wave_in)))) {
		return vec4(0.0);
	}
	return imageLoad(wave_in, p);
}

vec2 load_flow(ivec2 p) {
	if (any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, imageSize(flow_in)))) {
		return vec2(0.0);
	}
	return imageLoad(flow_in, p).rg;
}

// A dry neighbour mirrors the cell (zero slope at the wall): the wave bounces back.
float neighbour(ivec2 p, ivec2 offset, float centre) {
	if (depth_at(p + offset) <= 0.0) {
		return centre;
	}
	return load_wave(p + pc.shift.xy + offset).r;
}

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0)), f.x), f.y);
}

void main() {
	ivec2 p = ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = imageSize(wave_out);
	if (p.x >= size.x || p.y >= size.y) {
		return;
	}
	float depth = depth_at(p);
	if (depth <= 0.0) {
		imageStore(wave_out, p, vec4(0.0));
		imageStore(flow_out, p, vec4(0.0));
		return;
	}
	float dt = pc.step_info.x;
	float texel = pc.step_info.y;
	ivec2 src = p + pc.shift.xy;
	vec4 here = load_wave(src);
	float h = here.r;

	float n = neighbour(p, ivec2(0, -1), h);
	float s = neighbour(p, ivec2(0, 1), h);
	float w = neighbour(p, ivec2(-1, 0), h);
	float e = neighbour(p, ivec2(1, 0), h);
	float diagonals = neighbour(p, ivec2(-1, -1), h) + neighbour(p, ivec2(1, -1), h)
			+ neighbour(p, ivec2(-1, 1), h) + neighbour(p, ivec2(1, 1), h);
	// Nine point Laplacian: rings stay round instead of turning into squares.
	float lap = (4.0 * (n + s + w + e) + diagonals - 20.0 * h) / (6.0 * texel * texel);

	// Shallow water carries waves slower, so fronts bend towards the shore.
	float c = pc.step_info.z * sqrt(clamp(depth / 0.9, 0.12, 1.0));
	// The pull back to rest keeps a closed pond from slowly tilting or filling up, and makes
	// long waves outrun short ones, a little like real water.
	float v = here.g + (c * c * lap - 5.0 * h) * dt;
	// The sandy shallows eat energy, and a sponge at the window edge hides the boundary.
	vec2 rim = min(vec2(p), vec2(size - 1 - p)) / (vec2(size) * 0.08);
	float sponge = 1.0 - clamp(min(rim.x, rim.y), 0.0, 1.0);
	float damping = pc.step_info.w + sponge * sponge * 14.0 + (1.0 - smoothstep(0.0, 0.25, depth)) * 2.5;
	v *= exp(-damping * dt);

	// Wind chop: tiny drifting pushes, so the caustics live even on an untouched pond.
	vec2 world = pc.frame.xy + (vec2(p) + 0.5) * texel;
	vec2 drift = pc.frame.zw * pc.extra.x;
	float chop = noise((world - drift) * 2.3) - noise((world + drift.yx * 0.7) * 2.9 + 11.0);
	v += chop * pc.extra.y * dt;

	float next = h + v * dt;
	// Slight smoothing removes the checkerboard noise of the grid.
	next = mix(next, (n + s + w + e) * 0.25, 0.006);
	next *= exp(-0.08 * dt);
	next = clamp(next, -0.35, 0.35);

	// Surface drift: the wave carries energy along -v * slope; bodies add their own push.
	vec2 slope = vec2(e - w, s - n) / (2.0 * texel);
	vec2 flux = clamp(-v * slope * 4.0, vec2(-1.2), vec2(1.2));
	vec2 current = load_flow(src);
	vec2 velocity = current + flux + pc.frame.zw * 0.3;

	// Semi-Lagrangian: fetch foam and drift from where this water came from.
	vec2 from = vec2(src) - velocity * dt / texel;
	ivec2 base = ivec2(floor(from));
	vec2 f = from - vec2(base);
	float foam = mix(mix(load_wave(base).b, load_wave(base + ivec2(1, 0)).b, f.x),
			mix(load_wave(base + ivec2(0, 1)).b, load_wave(base + ivec2(1, 1)).b, f.x), f.y);
	vec2 carried = mix(mix(load_flow(base), load_flow(base + ivec2(1, 0)), f.x),
			mix(load_flow(base + ivec2(0, 1)), load_flow(base + ivec2(1, 1)), f.x), f.y);
	carried *= exp(-0.9 * dt);

	float agitation = max(length(slope) - 0.45, 0.0) * 0.8 + max(abs(v) - 0.7, 0.0) * 1.0;
	// Waves breaking against a wall or in the shallows throw up more foam.
	float walls = step(depth_at(p + ivec2(3, 0)), 0.0) + step(depth_at(p - ivec2(3, 0)), 0.0)
			+ step(depth_at(p + ivec2(0, 3)), 0.0) + step(depth_at(p - ivec2(0, 3)), 0.0);
	agitation += min(walls, 1.0) * max(abs(v) - 0.25, 0.0) * 1.5;
	foam += agitation * pc.extra.w * dt;
	foam *= exp(-dt / pc.extra.z);
	foam = max(foam - 0.07 * dt, 0.0);

	imageStore(wave_out, p, vec4(next, v, clamp(foam, 0.0, 1.0), 0.0));
	imageStore(flow_out, p, vec4(carried, 0.0, 0.0));
}
