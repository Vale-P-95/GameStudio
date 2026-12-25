// PROTOTYPE - NOT FOR PRODUCTION
// Living water, probe kernel: reads height, slope and drift under a few floating things, so
// the CPU gets them back through an asynchronous buffer read, never a texture stall.
#[compute]
#version 450

layout(local_size_x = 32, local_size_y = 1, local_size_z = 1) in;

layout(rgba16f, set = 0, binding = 0) uniform restrict readonly image2D surface_tex;
layout(rgba16f, set = 0, binding = 1) uniform restrict readonly image2D detail_tex;
layout(set = 0, binding = 2, std430) restrict readonly buffer Points {
	vec4 points[32]; // xy: texel.
};
layout(set = 0, binding = 3, std430) restrict writeonly buffer Results {
	vec4 results[64]; // per probe: surface texel, detail texel.
};

void main() {
	uint i = gl_GlobalInvocationID.x;
	ivec2 p = clamp(ivec2(points[i].xy), ivec2(0), imageSize(surface_tex) - 1);
	results[i * 2u] = imageLoad(surface_tex, p);
	results[i * 2u + 1u] = imageLoad(detail_tex, p);
}
