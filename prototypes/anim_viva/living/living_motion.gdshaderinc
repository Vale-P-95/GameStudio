// Pose memory on a skinned mesh. Include in any spatial shader and call
// living_deform() in vertex(). VERTEX arrives already skinned; the textures say how
// each bone would move it with inertia.
//
// bone_data: one column per skin bind, rows 0-2 flesh offset (3x4), row 3 joint
// bend, rows 4 and 5 the two ends of the bone before the joint. vertex_map: see vertex_map.gd.

uniform sampler2D bone_data : filter_nearest;
uniform sampler2D vertex_map : filter_nearest;
uniform float flesh_amount : hint_range(0.0, 2.0) = 1.2;
uniform float muscle_amount : hint_range(0.0, 1.0) = 0.18;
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

void living_deform(inout vec3 vertex, inout vec3 normal, uvec4 bones, vec4 weights, int vertex_id) {
	if (!living_on) {
		return;
	}
	vec4 info = texelFetch(vertex_map, ivec2(vertex_id % 1024, vertex_id / 1024), 0);
	vec3 still = vertex;
	// Muscle: the belly of a bone swells as the joint after it bends.
	if (info.g > 0.0) {
		int joint = int(info.b + 0.5);
		float bend = texelFetch(bone_data, ivec2(joint, 3), 0).r;
		// Outward from the bone, not along the normal: vertices split on a seam
		// share the position, so they move together and no crack opens.
		vec3 a = texelFetch(bone_data, ivec2(joint, 4), 0).xyz;
		vec3 axis = texelFetch(bone_data, ivec2(joint, 5), 0).xyz - a;
		vec3 out_of = still - a - axis * clamp(dot(still - a, axis) / max(dot(axis, axis), 1e-6), 0.0, 1.0);
		float far = length(out_of);
		if (far > 1e-4) {
			vertex += out_of / far * (info.g * min(bend / 1.6, 1.0) * info.a * muscle_amount);
		}
	}
	// Flesh: soft parts lag, overshoot and settle.
	if (info.r > 0.0) {
		vec3 moved = living_moved(still, bones, weights, 0);
		// Never past the lagged pose: further out, neighbouring bones pull apart.
		float give = min(info.r * flesh_amount, 1.0);
		vertex += (moved - still) * give;
		// The light follows the swing: turn the normal as the flesh turns.
		vec3 turned = living_moved(still + normal * 0.05, bones, weights, 0) - moved;
		normal = normalize(mix(normal, normalize(turned), give));
	}
}
