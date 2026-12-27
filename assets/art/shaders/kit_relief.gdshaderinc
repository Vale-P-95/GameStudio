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

// Beyond this ratio between its two sides a drawing of stone reads as streaks.
const float KIT_STREAKS = 3.0;
// Pixels of the atlas on a metre of stone or plaster laid again, as on the walls drawn well.
const float KIT_PER_METRE = 640.0;

// Many stones of the kit were modelled with a face whose drawing is pulled in one direction. There
// the stone and the plaster are laid again from the shape itself: seen from the side the face looks
// at, at their true size, inside the same zone of the atlas. `solid` and `outward` are the point
// (m) and the normal of the model, `place` and `up` the same in view space. When it returns true,
// `uv` and its derivatives are the new ones, and the picture runs along `right` and `rise` (model).
bool kit_lay_again(vec3 solid, vec3 outward, vec3 place, vec3 up, inout vec2 uv, inout vec2 ddx,
		inout vec2 ddy, out vec3 right, out vec3 rise) {
	right = vec3(1.0, 0.0, 0.0);
	rise = vec3(0.0, 1.0, 0.0);
	vec2 px = uv * KIT_ATLAS;
	bool stone = px.y >= 1024.0 && px.y < 2048.0;
	bool plaster = px.y >= 2048.0 && px.y < 3072.0 && px.x < 2048.0;
	// the pane of lit glass among the stones
	bool pane = all(lessThan(abs(px - vec2(2048.0, 1536.0)), vec2(44.0)));
	if (!(stone || plaster) || pane) {
		return false;
	}
	vec3 r1 = cross(dFdy(place), up);
	vec3 r2 = cross(up, dFdx(place));
	float det = dot(dFdx(place), r1);
	if (abs(det) < 1e-12) {
		return false;
	}
	vec3 grad_u = (r1 * ddx.x + r2 * ddy.x) * KIT_ATLAS / det;
	vec3 grad_v = (r1 * ddx.y + r2 * ddy.y) * KIT_ATLAS / det;
	float uu = dot(grad_u, grad_u);
	float vv = dot(grad_v, grad_v);
	float uv_lean = dot(grad_u, grad_v);
	float spread = length(vec2((uu - vv) * 0.5, uv_lean));
	float most = (uu + vv) * 0.5 + spread;
	float least = max((uu + vv) * 0.5 - spread, 0.0);
	// A face painted with a single point of the atlas is meant to be plain.
	if (most < 60.0 * 60.0 || most < least * KIT_STREAKS * KIT_STREAKS) {
		return false;
	}
	vec3 side = abs(outward);
	if (side.y >= side.x && side.y >= side.z) {
		rise = vec3(0.0, 0.0, outward.y < 0.0 ? 1.0 : -1.0);
	} else if (side.x >= side.z) {
		right = vec3(0.0, 0.0, outward.x < 0.0 ? 1.0 : -1.0);
	} else {
		right = vec3(outward.z < 0.0 ? -1.0 : 1.0, 0.0, 0.0);
	}
	float top = stone ? floor(px.y / 512.0) * 512.0 : 2048.0;
	vec2 from = vec2(0.0, top + 16.0);
	vec2 size = vec2(2048.0, stone ? 480.0 : 992.0);
	vec2 met = vec2(dot(solid, right), -dot(solid, rise)) * KIT_PER_METRE / size;
	float turn = 1.0;
	if (stone) {
		// Each course starts elsewhere along the drawing. Laid there and back it showed butterflies.
		met.x += fract(sin(floor(met.y) * 12.9898) * 43758.5453);
	} else {
		// The plaster closes on itself sideways, not upwards: every other strip is upside down.
		turn = mod(floor(met.y), 2.0) < 0.5 ? 1.0 : -1.0;
	}
	vec2 part = fract(met);
	part.y = turn > 0.0 ? part.y : 1.0 - part.y;
	uv = (from + part * size) / KIT_ATLAS;
	vec2 scale = vec2(1.0, turn) * KIT_PER_METRE / KIT_ATLAS;
	vec3 along_x = dFdx(solid);
	vec3 along_y = dFdy(solid);
	ddx = vec2(dot(along_x, right), -dot(along_x, rise)) * scale;
	ddy = vec2(dot(along_y, right), -dot(along_y, rise)) * scale;
	rise *= turn;
	return true;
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
