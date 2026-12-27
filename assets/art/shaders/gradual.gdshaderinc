// Levels of detail that change over without a jump. The engine swaps the level of a whole
// MultiMesh at once; here the parts of the next level grow and those of the old one thin out on
// their own, stem by stem, each at its own distance from its own plant, and all is over before
// the engine swaps. Written into the meshes by GradualLevels; a mesh without its data is whole.
// CUSTOM2.xyz = from the vertex to the middle of its stem; w = what the distances follow: 0 the
// metres, 1 the size of the pixels like the levels of a mesh, from 2 on also a patch whose blades
// widen while others go (w - 1 = width they have already).
// CUSTOM3.xy = distance (m) where the vertex starts to grow and to thin out; 0 = never.
// Metres of today against those of the reference screen, at the same size on screen: set by
// DrawDistance.
global uniform float plant_reach;
// TRIAL, not for the main: 1 = no stem widened, 2 = the work of gradual() done twice.
global uniform float plant_trial;
// Slot 8 is `vanish`, 9 the tint of the leaves. A tree larger than its model keeps its levels
// for longer.
instance uniform float plant_size : instance_index(10) = 1.0;
// Length of one change, as a share of the distance where it starts.
const float GRADUAL_WIDTH = 0.06;
// Pixels under which a stem is not drawn thinner, and how much it may widen for it.
const float GRADUAL_PIXELS = 1.15;
const float GRADUAL_WIDEST = 2.5;
// The same for a blade seen from its side: it grows mostly in depth, where nobody sees it.
const float GRADUAL_WIDEST_ASIDE = 5.0;

// How far a plant is for its levels of detail (m).
float gradual_away(float kind, mat4 model, vec3 from, vec3 eye) {
	float away = distance(from, eye);
	if (kind < 0.5) {
		return away;
	}
	return away / (plant_reach * min(length(model[1].xyz), plant_size));
}

// 1 = whole, 0 = gone.
float gradual_share(vec2 span, float away) {
	float share = 1.0;
	if (span.x > 0.0) {
		share = smoothstep(span.x, span.x * (1.0 + GRADUAL_WIDTH), away);
	}
	if (span.y > 0.0) {
		share *= 1.0 - smoothstep(span.y, span.y * (1.0 + GRADUAL_WIDTH), away);
	}
	return share;
}

// Width of the blades that stay in a scattered patch (GrassMeshes.THINNER: 1.4 past the first
// distance, 2.3 past the second).
float gradual_width(float kind, float away) {
	if (kind < 1.5) {
		return 1.0;
	}
	float grown = 1.0 + 0.4 * smoothstep(15.1, 19.1, away) + 0.9 * smoothstep(35.3, 45.0, away);
	return max(grown / (kind - 1.0), 1.0);
}

// The vertex of a plant. `lens` = PROJECTION_MATRIX[1][1], `lines` = height of the screen in
// pixels, 0 in the shadows: there nothing is widened.
vec3 gradual_once(vec3 vertex, vec4 inward, vec2 span, mat4 model, vec3 eye, float lens, float lines) {
	if (inward == vec4(0.0) && span == vec2(0.0)) {
		return vertex;
	}
	float share = gradual_share(span, gradual_away(inward.w, model, model[3].xyz, eye));
	if (share <= 0.0) {
		// All the corners in one point: nothing is drawn.
		return vec3(0.0);
	}
	float wide = 1.0;
	if (lines > 0.0) {
		vec3 way = mat3(model) * inward.xyz;
		vec3 sight = (model * vec4(vertex, 1.0)).xyz - eye;
		float away2 = dot(sight, sight);
		float half2 = dot(way, way);
		// What the eye sees of the width: a blade turned to its side shows less of it.
		float along = dot(way, sight);
		float seen2 = max(half2 - along * along / max(away2, 1e-6), 1e-10);
		float least = GRADUAL_PIXELS / (abs(lens) * lines);
		// Wide enough: no roots to take, and it is so for nearly all of them.
		if (least * least * away2 > seen2 && half2 > 2.5e-11) {
			float widest = mix(GRADUAL_WIDEST_ASIDE, GRADUAL_WIDEST, sqrt(seen2 / half2));
			wide = min(least * sqrt(away2 / seen2), widest);
		}
	}
	return vertex + inward.xyz * (1.0 - share * wide);
}

vec3 gradual(vec3 vertex, vec4 inward, vec2 span, mat4 model, vec3 eye, float lens, float lines) {
	vec3 once = gradual_once(vertex, inward, span, model, eye, lens, plant_trial == 1.0 ? 0.0 : lines);
	if (plant_trial == 2.0) {
		// Zero at run time, but the compiler cannot know it.
		float nothing = plant_trial - 2.0;
		vec3 twice = gradual_once(vertex + nothing, inward + nothing, span + nothing, model, eye + nothing,
				lens + nothing, lines);
		once = mix(once, twice, 0.5);
	}
	return once;
}
