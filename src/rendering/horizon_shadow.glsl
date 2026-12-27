#[compute]
#version 450
// Shadow map seen from above, from a height field: every cell marches toward the sun and keeps,
// RELATIVE to its ground, the shadow of the solids (terrain, houses) and the base-top interval of
// the shadow of the crowns. The sun is a disc: the march follows the rays to its upper and lower
// edge together. Under the first no sun is seen, over the second all of it, between them lies the
// penumbra, sharp at the foot of a wall and wide at the far tip of its shadow.
layout(local_size_x = 8, local_size_y = 8) in;

// R ground, G solid (ground or roof), B crown top, A crown base.
layout(set = 0, binding = 0) uniform sampler2D field_linear;
layout(set = 0, binding = 1) uniform sampler2D field_nearest;
layout(set = 0, binding = 2, rgba16f) uniform restrict writeonly image2D out_shadow;
layout(set = 0, binding = 3, r16f) uniform restrict writeonly image2D out_crown_far;

layout(push_constant, std430) uniform Params {
	vec2 sun_dir;      // flat direction toward the sun
	float tan_mid;     // tangent of the elevation of the centre, the upper and the lower edge
	float tan_high;
	float tan_low;
	float cell;        // metres per cell
	float growth;      // growth of the step with distance
	float max_height;  // highest point of the field
	float softness;    // half the penumbra of a crown, per metre of distance
	int row_from;
	int size;
	int spare;
} p;

const float NOTHING = -4.0;
const vec2 NO_CROWN = vec2(-1000.0, 1000.0);

float crown_soft(float d) {
	return clamp(d * p.softness, 0.5, 8.0);
}

// How much of the low band (0-4 m) a crown shadow covers.
float cover(vec2 crown, float soft) {
	return min(crown.x + soft, 4.0) - max(crown.y - soft, 0.0);
}

void main() {
	ivec2 c = ivec2(gl_GlobalInvocationID.xy) + ivec2(0, p.row_from);
	if (c.x >= p.size || c.y >= p.size) return;
	float inv_world = 1.0 / (float(p.size) * p.cell);
	vec2 uv0 = (vec2(c) + 0.5) / float(p.size);
	float h0 = textureLod(field_linear, uv0, 0.0).r;

	float dark = NOTHING;  // under this height the whole sun is hidden
	float lit = NOTHING;   // over this one all of it is seen
	vec2 crown = NO_CROWN; // (top, base)
	float crown_d = 0.0;
	float d = p.cell;
	for (int i = 0; i < 400; i++) {
		float stride_len = max(p.cell, d * p.growth);
		// Rounded up: a cell is never narrower than the step, so no wall is stepped over.
		float level = ceil(log2(stride_len / p.cell) - 0.001);
		vec2 uv = uv0 + p.sun_dir * d * inv_world;
		if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) break;
		float soft = crown_soft(d);
		// No farther point can count any more.
		if (p.max_height - d * p.tan_low - h0 < max(lit, 0.0) - soft) break;
		vec4 near_cell = textureLod(field_nearest, uv, level);
		// The ground is smooth, but between two cells a thin wall must keep its whole height.
		float g = textureLod(field_linear, uv, level).r;
		if (near_cell.g > near_cell.r + 0.5) g = max(g, near_cell.g);
		dark = max(dark, g - d * p.tan_high - h0);
		lit = max(lit, g - d * p.tan_low - h0);
		if (near_cell.b > near_cell.a) {
			vec2 n = near_cell.ba - d * p.tan_mid - h0;
			if (n.x > -soft) {
				float old_soft = crown_soft(crown_d);
				if (crown.x < crown.y) {
					crown = n;
					crown_d = d;
				} else if (n.y <= crown.x + 0.5 && n.x >= crown.y - 0.5) {
					// They touch: join them.
					crown = vec2(max(crown.x, n.x), min(crown.y, n.y));
				} else if (cover(n, soft) > cover(crown, old_soft)) {
					crown = n;
					crown_d = d;
				}
			}
		}
		d += stride_len;
	}
	imageStore(out_shadow, c, vec4(dark, lit, crown));
	imageStore(out_crown_far, c, vec4(crown_d));
}
