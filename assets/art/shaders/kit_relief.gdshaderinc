// Real relief for the building kit. The atlas of a land (tools/art/material_maker/atlas_volume.py)
// keeps in one texture the slope of the surface (rg), its height (b, 1 = highest) and how much of
// the sky its hollows see (a). With it a flat wall gets depth: the eye looks past the edge of a
// stone into the joint (parallax), and the stone throws its shadow there.
// The depth is written in pixels of the atlas, so it follows the size of the pattern on each
// piece: about 1100 pixels are one metre on a house, more on a small object.

// Direction to the sun or the moon and how strong it shines, set by DayNightCycle.
global uniform vec4 sun_glint;

const float KIT_ATLAS = 4096.0;
const int KIT_STEPS_MOST = 14;
const int KIT_SUN_STEPS = 5;

// Depth of the relief (pixels) in the zone of the atlas and the borders the ray must not cross.
float kit_zone(vec2 px, out vec4 edges) {
	if (px.y < 1024.0) {
		float row = floor(px.y / 512.0) * 512.0;
		edges = vec4(0.0, row, KIT_ATLAS, row + 512.0);
		return 13.0;  // boards
	}
	if (px.y < 2048.0) {
		float row = floor(px.y / 512.0) * 512.0;
		edges = vec4(0.0, row, KIT_ATLAS, row + 512.0);
		return 26.0;  // stone
	}
	if (px.y < 3072.0) {
		float left = px.x < 2048.0 ? 0.0 : 2048.0;
		edges = vec4(left, 2048.0, left + 2048.0, 3072.0);
		return px.x < 2048.0 ? 16.0 : 26.0;  // plaster, turf
	}
	if (px.x < 2048.0) {
		edges = vec4(0.0, 3072.0, 2048.0, KIT_ATLAS);
		return 40.0;  // thatch, shakes, hides
	}
	vec2 cell = floor(px / 512.0) * 512.0;
	edges = vec4(cell, cell + 512.0);
	return px.y < 3584.0 ? 9.0 : 0.0;  // cut wood, cloth, wicker; glass and shadow stay flat
}

vec2 kit_keep(vec2 uv, vec4 edges) {
	return clamp(uv, (edges.xy + 1.5) / KIT_ATLAS, (edges.zw - 1.5) / KIT_ATLAS);
}

// Where the look `sight` (from the eye, view space) meets the relief: returns the new coordinate,
// and in `sunlit` how much of the sun reaches that point. `share` fades it all out with distance.
vec2 kit_relief(sampler2D relief, vec2 uv, vec2 ddx, vec2 ddy, vec3 place, vec3 up, vec3 to_sun,
		float share, out float sunlit) {
	sunlit = 1.0;
	vec4 edges;
	float depth = kit_zone(uv * KIT_ATLAS, edges) * share;
	vec3 p_dx = dFdx(place);
	vec3 p_dy = dFdy(place);
	vec3 r1 = cross(p_dy, up);
	vec3 r2 = cross(up, p_dx);
	float det = dot(p_dx, r1);
	if (depth < 0.5 || abs(det) < 1e-12) {
		return uv;
	}
	// How the coordinate changes for a metre along the surface.
	vec3 grad_u = (r1 * ddx.x + r2 * ddy.x) / det;
	vec3 grad_v = (r1 * ddx.y + r2 * ddy.y) / det;
	float scale = sqrt(length(cross(grad_u, grad_v)));
	if (scale < 1e-6) {
		return uv;
	}
	// A picture stretched along a beam has no true shape to look into.
	float lu = length(grad_u);
	float lv = length(grad_v);
	depth *= 1.0 - smoothstep(3.0, 7.0, max(lu, lv) / max(min(lu, lv), 1e-6));
	// A leaf or a cloth painted with a few pixels of the atlas has only a colour, no drawing.
	depth *= smoothstep(70.0, 200.0, KIT_ATLAS * scale);
	if (depth < 0.5) {
		return uv;
	}
	float metres = depth / KIT_ATLAS / scale;
	vec3 sight = normalize(place);
	float into = -dot(sight, up);
	vec3 along = (sight + up * into) / max(into, 0.28);
	vec2 slide = vec2(dot(grad_u, along), dot(grad_v, along)) * metres;
	// The wider side of the pixel: a sharper picture turns the shadow into loose dots.
	float texels = KIT_ATLAS * max(length(ddx), length(ddy));
	float lod = max(log2(texels), 0.0);
	float gap = 1.0 - textureLod(relief, uv, lod).b;
	float at_depth = 0.0;
	if (gap > 0.01) {
		int steps = clamp(int(length(slide) * KIT_ATLAS / (3.0 * max(texels, 1.0))) + 2, 3, KIT_STEPS_MOST);
		float step_down = 1.0 / float(steps);
		float before = gap;
		float above = 0.0;
		for (int i = 1; i <= steps; i++) {
			at_depth = step_down * float(i);
			gap = 1.0 - at_depth - textureLod(relief, kit_keep(uv + slide * at_depth, edges), lod).b;
			if (gap <= 0.0) {
				break;
			}
			above = at_depth;
			before = gap;
		}
		at_depth = mix(above, at_depth, clamp(before / max(before - gap, 1e-4), 0.0, 1.0));
	}
	vec2 met = kit_keep(uv + slide * at_depth, edges);
	// The same walk from there towards the sun.
	float high = dot(to_sun, up);
	if (high > 0.02) {
		vec3 out_there = (to_sun - up * high) / max(high, 0.22);
		vec2 climb = vec2(dot(grad_u, out_there), dot(grad_v, out_there)) * metres;
		float from = 1.0 - at_depth;
		float hidden = 0.0;
		for (int i = 1; i <= KIT_SUN_STEPS; i++) {
			// closer steps near the point: a thin joint is dark at its edge first
			float t = float(i) / float(KIT_SUN_STEPS);
			t *= t;
			float over = textureLod(relief, kit_keep(met + climb * t * (1.0 - from), edges), lod).b
					- from - t * (1.0 - from);
			hidden = max(hidden, over);
		}
		sunlit = 1.0 - smoothstep(0.02, 0.22, hidden) * share;
	}
	return met;
}
