// PROTOTYPE - NOT FOR PRODUCTION
// Virtual texture: only the visible pages are in memory, in a texture array of fixed size.
//
// Reads per pixel: 1 table read (texelFetch) + 1 filtered read for each map.
// Usage, in fragment():
//   VtTile tile = vt_locate(vt_table, UV, dFdx(UV), dFdy(UV));
//   ALBEDO = vt_read(vt_albedo, tile).rgb;
//   NORMAL_MAP = vec3(vt_read(vt_normal, tile).xy, 1.0);
//
// Every tile holds its own half-size mip, so the card blends level L and L + 1 inside one tile.
// Samplers must be filter_linear_mipmap_anisotropic, repeat_disable.

#ifndef VT_PAYLOAD
#define VT_PAYLOAD 128.0
#define VT_BORDER 8.0
#endif
// Longest footprint, in short sides. A read reaches VT_ANISOTROPY texels from the pixel, plus 2 for the
// bilinear filter of the half-size mip: 6 + 2 = VT_BORDER. The sampler of the project may be 8x or 16x.
#ifndef VT_ANISOTROPY
#define VT_ANISOTROPY 6.0
#endif
#define VT_FADE 9.0 // VtStreamer.fade_ticks: 0.15 s.

global uniform float vt_now; // Clock of VtStreamer, 60 ticks a second, 1 to 255.

const float VT_TILE = VT_PAYLOAD + 2.0 * VT_BORDER;

struct VtTile {
	vec3 uvw;
	vec2 dx;
	vec2 dy;
	float wanted; // Exact level the pixel asks for.
	float found; // Level of the resident page.
};

// Axes of the ellipse that the pixel covers on the texture (one circle of the screen through the
// derivatives). The Vulkan rule max(|dx|, |dy|) may be 1.41 times shorter than the true long side, and
// cards differ on which one they use. Handing over the axes themselves makes them all agree.
void vt_axes(vec2 dx, vec2 dy, out vec2 longest, out vec2 shortest) {
	float half_gap = 0.5 * (dx.x * dx.x + dy.x * dy.x - dx.y * dx.y - dy.y * dy.y);
	float mixed = dx.x * dx.y + dy.x * dy.y;
	float spread = sqrt(half_gap * half_gap + mixed * mixed);
	vec2 along = half_gap >= 0.0 ? vec2(half_gap + spread, mixed) : vec2(mixed, spread - half_gap);
	float size = length(along);
	along = size > 0.0 ? along / size : vec2(1.0, 0.0);
	float a = sqrt(0.5 * (dot(dx, dx) + dot(dy, dy)) + spread);
	float b = abs(dx.x * dy.y - dx.y * dy.x) / max(a, 1e-20);
	longest = along * a;
	// Never thinner than the anisotropy allows, so the card finds the same level as vt_level().
	shortest = vec2(-along.y, along.x) * max(b, a / VT_ANISOTROPY);
}

float vt_level(vec2 dx_texels, vec2 dy_texels) {
	vec2 longest, shortest;
	vt_axes(dx_texels, dy_texels, longest, shortest);
	return log2(max(length(shortest), 1e-6));
}

VtTile vt_locate_level(sampler2D table, vec2 uv, vec2 dx, vec2 dy, float wanted, int level) {
	ivec2 finest = textureSize(table, 0);
	uv = fract(uv);
	ivec2 page = min(ivec2(uv * vec2(finest >> level)), (finest >> level) - 1);
	// R = slot, G = rest of the slot and level, B = when the page arrived (0 = long ago).
	uvec3 entry = uvec3(texelFetch(table, page, level).rgb * 255.0 + 0.5);
	int found = int(entry.y >> 4u);
	vec2 pages = vec2(finest >> found);
	vec2 inside = fract(uv * pages);
	VtTile tile;
	tile.uvw = vec3((inside * VT_PAYLOAD + VT_BORDER) / VT_TILE, float(entry.x | ((entry.y & 15u) << 8u)));
	vec2 scale = pages * (VT_PAYLOAD / VT_TILE);
	tile.dx = dx * scale;
	tile.dy = dy * scale;
	tile.wanted = wanted;
	tile.found = float(found);
#ifndef VT_NO_FADE
	// A new page starts from its own half-size mip, which is what the coarser page was showing, and
	// sharpens. Only the short side grows: the footprint gets rounder, never longer than 2 texels more.
	if (entry.z > 0u) {
		float age = mod(vt_now - float(entry.z) + 255.0, 255.0) / VT_FADE;
		float least = exp2(1.0 - min(age, 1.0)) / VT_TILE;
		float shortest = length(tile.dy);
		if (shortest < least) {
			vec2 along = tile.dx / max(length(tile.dx), 1e-20);
			tile.dx = along * max(length(tile.dx), least);
			tile.dy = vec2(-along.y, along.x) * least;
			tile.wanted = max(wanted, tile.found + log2(least * VT_TILE));
		}
	}
#endif
	return tile;
}

// Square textures. dx and dy are the derivatives of the continuous uv, taken before any fract().
VtTile vt_locate(sampler2D table, vec2 uv, vec2 dx, vec2 dy) {
	ivec2 finest = textureSize(table, 0);
	vec2 size = vec2(finest) * VT_PAYLOAD;
	vec2 longest, shortest;
	vt_axes(dx, dy, longest, shortest);
	float wanted = log2(max(length(shortest) * size.x, 1e-6));
	int coarsest = findMSB(finest.x);
	return vt_locate_level(table, uv, longest, shortest, wanted, clamp(int(floor(wanted)), 0, coarsest));
}

// Anisotropic filter written by hand, for renderers whose textureGrad ignores anisotropy (lavapipe).
// Define VT_SHADER_PROBES to use it: one read per probe, for checks only.
// dx is the long side, dy the short one.
int vt_probe_count(vec2 dx, vec2 dy) {
	return clamp(int(ceil(length(dx) / max(length(dy), 1e-20) - 0.001)), 1, int(VT_ANISOTROPY));
}

vec4 vt_read(sampler2DArray cache, VtTile tile) {
#ifdef VT_SHADER_PROBES
	int count = vt_probe_count(tile.dx, tile.dy);
	vec4 sum = vec4(0.0);
	for (int i = 0; i < count; i++) {
		vec2 offset = tile.dx * ((float(i) + 0.5) / float(count) - 0.5);
		sum += textureLod(cache, tile.uvw + vec3(offset, 0.0), max(tile.wanted - tile.found, 0.0));
	}
	return sum / float(count);
#else
	return textureGrad(cache, tile.uvw, tile.dx, tile.dy);
#endif
}

vec4 vt_sample(sampler2D table, sampler2DArray cache, vec2 uv, vec2 dx, vec2 dy) {
	return vt_read(cache, vt_locate(table, uv, dx, dy));
}

// Classic form for tiles without a mip: two tables and two tiles. 2 + 2 reads per map.
vec4 vt_sample_two(sampler2D table, sampler2DArray cache, vec2 uv, vec2 dx, vec2 dy) {
	ivec2 finest = textureSize(table, 0);
	vec2 size = vec2(finest) * VT_PAYLOAD;
	float coarsest = float(findMSB(finest.x));
	vec2 longest, shortest;
	vt_axes(dx, dy, longest, shortest);
	float wanted = clamp(log2(max(length(shortest) * size.x, 1e-6)), 0.0, coarsest);
	int level = int(floor(wanted));
	VtTile fine = vt_locate_level(table, uv, longest, shortest, wanted, level);
	VtTile coarse = vt_locate_level(table, uv, longest, shortest, wanted, min(level + 1, int(coarsest)));
	return mix(vt_read(cache, fine), vt_read(cache, coarse), fract(wanted));
}
