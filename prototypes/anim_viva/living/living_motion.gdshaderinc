// Pose memory on a skinned mesh. Include in any spatial shader and call
// living_deform() in vertex(). VERTEX arrives already skinned; the textures say how
// each bone would move it with inertia and where it was a moment ago.
//
// bone_data: one column per skin bind, rows 0-2 flesh offset (3x4), rows 3-5 past
// offset, row 6 joint bend. vertex_map: see vertex_map.gd.

uniform sampler2D bone_data : filter_nearest;
uniform sampler2D vertex_map : filter_nearest;
uniform float flesh_amount : hint_range(0.0, 2.0) = 1.0;
uniform float muscle_amount : hint_range(0.0, 1.0) = 0.22;
uniform float smear_amount : hint_range(0.0, 4.0) = 1.5;
// Metres of travel in smear_seconds below which nothing smears.
uniform float smear_threshold = 0.09;
// Ink strokes per metre.
uniform float streak_density = 30.0;
uniform bool living_on = true;

vec3 living_moved(vec3 p, uvec4 bones, vec4 weights, int row) {
	vec3 sum = vec3(0.0);
	float total = 0.0;
	vec4 h = vec4(p, 1.0);
	for (int k = 0; k < 4; k++) {
		if (weights[k] > 0.0) {
			int b = int(bones[k]);
			sum += weights[k] * vec3(
					dot(texelFetch(bone_data, ivec2(b, row), 0), h),
					dot(texelFetch(bone_data, ivec2(b, row + 1), 0), h),
					dot(texelFetch(bone_data, ivec2(b, row + 2), 0), h));
			total += weights[k];
		}
	}
	return total > 0.0 ? sum / total : p;
}

float living_noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n = i.x + i.y * 57.0 + i.z * 113.0;
	vec4 a = fract(sin(vec4(n, n + 1.0, n + 57.0, n + 58.0)) * 43758.5453);
	vec4 b = fract(sin(vec4(n, n + 1.0, n + 57.0, n + 58.0) + 113.0) * 43758.5453);
	return mix(mix(mix(a.x, a.y, f.x), mix(a.z, a.w, f.x), f.y),
			mix(mix(b.x, b.y, f.x), mix(b.z, b.w, f.x), f.y), f.z);
}

void living_deform(inout vec3 vertex, inout vec3 normal, uvec4 bones, vec4 weights, int vertex_id) {
	if (!living_on) {
		return;
	}
	vec4 info = texelFetch(vertex_map, ivec2(vertex_id % 1024, vertex_id / 1024), 0);
	vec3 still = vertex;
	// Muscle: the belly of a bone swells as the joint after it bends.
	if (info.g > 0.0) {
		float bend = texelFetch(bone_data, ivec2(int(info.b), 6), 0).r;
		vertex += normal * (info.g * min(bend / 1.6, 1.0) * info.a * muscle_amount);
	}
	// Flesh: soft parts lag, overshoot and settle.
	if (info.r > 0.0) {
		vec3 moved = living_moved(still, bones, weights, 0);
		vertex += (moved - still) * info.r * flesh_amount;
		// The light follows the swing: turn the normal as the flesh turns.
		vec3 turned = living_moved(still + normal * 0.05, bones, weights, 0) - moved;
		normal = normalize(mix(normal, normalize(turned), clamp(info.r * flesh_amount, 0.0, 1.0)));
	}
}

// Brush stroke: pulls a copy of a fast part back to where it was, in separate
// bristles. [param still] is the skinned vertex before living_deform(). Returns
// how far along the stroke the vertex is (0 = not part of it).
float living_stroke(inout vec3 vertex, vec3 still, vec3 normal, uvec4 bones, vec4 weights, int vertex_id) {
	float smears = fract(texelFetch(vertex_map, ivec2(vertex_id % 1024, vertex_id / 1024), 0).b) * 2.0;
	if (!living_on || smear_amount <= 0.0 || smears <= 0.0) {
		return 0.0;
	}
	vec3 trail = living_moved(still, bones, weights, 3) - still;
	float travel = length(trail);
	if (travel <= smear_threshold) {
		return 0.0;
	}
	float behind = smoothstep(-0.1, 0.5, dot(normal, trail / travel));
	float bristle = 0.25 + 0.75 * smoothstep(0.3, 0.75, living_noise(still * streak_density));
	float pull = smears * behind * bristle * smoothstep(smear_threshold, smear_threshold * 2.0, travel);
	vertex += trail * pull * smear_amount;
	return pull;
}
