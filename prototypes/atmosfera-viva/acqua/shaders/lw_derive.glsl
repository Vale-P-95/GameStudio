// PROTOTYPE - NOT FOR PRODUCTION
// Living water, derive kernel: once per rendered frame, turns the state into the two textures
// the materials sample. surface: height, slope x, slope z, foam. detail: curvature, drift xz,
// vertical speed.
#[compute]
#version 450

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(rgba16f, set = 0, binding = 0) uniform restrict readonly image2D wave;
layout(rg16f, set = 0, binding = 1) uniform restrict readonly image2D flow;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2D surface_out;
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image2D detail_out;

layout(push_constant, std430) uniform Params {
	vec4 info; // x: texel size.
}
pc;

vec4 load(ivec2 p) {
	return imageLoad(wave, clamp(p, ivec2(0), imageSize(wave) - 1));
}

void main() {
	ivec2 p = ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = imageSize(wave);
	if (p.x >= size.x || p.y >= size.y) {
		return;
	}
	float texel = pc.info.x;
	vec4 c = load(p);
	// A two texel stencil: smoother normals and caustics than the raw grid.
	float w = load(p - ivec2(2, 0)).r;
	float e = load(p + ivec2(2, 0)).r;
	float n = load(p - ivec2(0, 2)).r;
	float s = load(p + ivec2(0, 2)).r;
	vec2 slope = vec2(e - w, s - n) / (4.0 * texel);
	float curvature = (w + e + n + s - 4.0 * c.r) / (4.0 * texel * texel);
	float foam = c.b * 0.4 + 0.15 * (load(p - ivec2(1, 0)).b + load(p + ivec2(1, 0)).b
			+ load(p - ivec2(0, 1)).b + load(p + ivec2(0, 1)).b);
	imageStore(surface_out, p, vec4(c.r, slope, foam));
	imageStore(detail_out, p, vec4(curvature, imageLoad(flow, p).rg, c.g));
}
