#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Paints the cloud shapes once per map update, so that sky, shadows, puddles and rain read
// one texel instead of carving the noise again in every pixel.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(set = 0, binding = 0) uniform sampler2D sky_state;
layout(set = 0, binding = 1) uniform sampler2D noise_map;
layout(rgba8, set = 0, binding = 2) uniform restrict writeonly image2D cloud_out;

layout(push_constant, std430) uniform Params {
	vec4 air; // xy metres travelled by the air, z map size (m), w unused
} p;

void main() {
	ivec2 size = imageSize(cloud_out);
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	vec2 uv = (vec2(cell) + 0.5) / vec2(size);
	vec2 air = uv - p.air.xy / p.air.z;
	// The noise bends the map lookup, so no cloud keeps the round outline of the simulation.
	vec2 bend = vec2(textureLod(noise_map, air * 3.0, 0.0).r,
			textureLod(noise_map, air * 3.0 + vec2(0.43, 0.19), 0.0).r) - 0.5;
	vec4 state = textureLod(sky_state, uv + bend * 0.07, 0.0);
	float water = state.g;
	// Cellular distance: high at the cell centres, so each cell is a round heap.
	float heap = textureLod(noise_map, air + vec2(0.17, 0.53) + bend * 0.12, 0.0).g;
	float billow = textureLod(noise_map, air * 3.0 + vec2(0.31, 0.77) + bend * 0.1, 0.0).g;
	float brush = textureLod(noise_map, air * 9.0, 0.0).b;
	float shape = water * 1.5 + (heap - 0.6) * 1.15 + (billow - 0.6) * 0.45
			+ (brush - 0.5) * 0.04 - 0.62 + state.a * 0.25;
	float thick = clamp(shape, 0.0, 1.0) * smoothstep(0.03, 0.25, water);
	imageStore(cloud_out, cell, vec4(thick, state.b, state.a, 1.0));
}
