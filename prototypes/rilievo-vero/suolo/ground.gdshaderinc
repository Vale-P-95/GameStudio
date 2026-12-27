// PROTOTYPE - NOT FOR PRODUCTION
// The ground both meshes share (ring near the hero, plain grid farther): four materials on the
// XZ plane, joined by height. The surface is a height field:
//     Y(xz) = terrain(xz) + fade * max over i of ( depth_i * (h_i - level_i) + BURY * (w_i - w_max) )
// so a stone comes out of the earth where its share grows, and shape, colour and shadow agree.

const float BURY = 0.22;      // metres a material sinks when its share drops from 1 to 0
const float SEAM = 0.008;     // metres of rounding where two materials meet
const float TEXELS = 1024.0;  // side of the height maps

uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D share_map : filter_linear, repeat_disable;
uniform sampler2DArray colours : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normals : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray horizon0 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray horizon1 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tile;
uniform vec4 depth;
uniform vec4 level;
// Metres from the hero where the relief starts to sink into the plain ground, and where it ends.
uniform vec2 relief_fade = vec2(20.0, 30.0);
uniform vec2 target;
uniform float relief_gain = 1.0;

// The two materials that matter at a point, with their offset in metres.
struct Pick {
	ivec2 id;
	vec2 drop;
};

float terrain_height(vec2 xz) {
	ivec2 c = ivec2(floor(xz));
	vec2 f = xz - vec2(c);
	float a = texelFetch(height_map, c, 0).r;
	float b = texelFetch(height_map, c + ivec2(1, 0), 0).r;
	float d = texelFetch(height_map, c + ivec2(0, 1), 0).r;
	float e = texelFetch(height_map, c + ivec2(1, 1), 0).r;
	return mix(mix(a, b, f.x), mix(d, e, f.x), f.y);
}

vec3 terrain_normal(vec2 xz) {
	const float s = 1.0;
	float x = terrain_height(xz + vec2(s, 0.0)) - terrain_height(xz - vec2(s, 0.0));
	float z = terrain_height(xz + vec2(0.0, s)) - terrain_height(xz - vec2(0.0, s));
	return normalize(vec3(-x, 2.0 * s, -z));
}

Pick pick_ground(vec2 xz) {
	vec4 w = textureLod(share_map, (xz + 0.5) / vec2(textureSize(share_map, 0)), 0.0);
	ivec2 id = w.y > w.x ? ivec2(1, 0) : ivec2(0, 1);
	for (int i = 2; i < 4; i++) {
		if (w[i] > w[id.x]) {
			id = ivec2(i, id.x);
		} else if (w[i] > w[id.y]) {
			id.y = i;
		}
	}
	return Pick(id, vec2(0.0, (w[id.y] - w[id.x]) * BURY));
}

// Heights in metres of the two materials. `foot` = metres one sample stands for: it sets the mip.
vec2 two_levels(Pick p, vec2 xz, float foot) {
	float ta = tile[p.id.x];
	float h = textureLod(reliefs, vec3(xz / ta, float(p.id.x)), log2(foot * TEXELS / ta)).r;
	vec2 r = vec2((h - level[p.id.x]) * depth[p.id.x], -1.0);
	// The second one is read only where it can come through.
	if (p.drop.y > -0.14) {
		float tb = tile[p.id.y];
		h = textureLod(reliefs, vec3(xz / tb, float(p.id.y)), log2(foot * TEXELS / tb)).r;
		r.y = (h - level[p.id.y]) * depth[p.id.y] + p.drop.y;
	}
	return r;
}

float joined(vec2 l) {
	float h = max(SEAM - abs(l.x - l.y), 0.0) / SEAM;
	return max(l.x, l.y) + h * h * SEAM * 0.25;
}

float relief_strength(vec2 xz) {
	return relief_gain * (1.0 - smoothstep(relief_fade.x, relief_fade.y, distance(xz, target)));
}
