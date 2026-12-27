// Pose memory on a creature's body (src/gameplay/creatures/living): soft flesh that
// lags, overshoots and settles, and muscles that swell as a joint bends. Include
// and call living_deform() at the start of vertex(), with VERTEX already skinned.
//
// CUSTOM0 (LivingMesh): r softness, g muscle weight, b bind of the driving joint,
// a distance from the bone. bone_data: one column per skin bind, rows 0-2 the offset
// of the lagged pose (3x4), row 3 the bend of the joint (r). Rows 4 and 5, in the column
// of a joint, are the two ends of the bone before it, which the muscle wraps.

uniform sampler2D bone_data : filter_nearest;
uniform float flesh_amount : hint_range(0.0, 2.0) = 1.2;
uniform float muscle_amount : hint_range(0.0, 1.0) = 0.18;

vec3 living_moved(vec3 p, uvec4 bones, vec4 weights) {
	vec3 sum = vec3(0.0);
	float total = 0.0;
	vec4 h = vec4(p, 1.0);
	for (int k = 0; k < 4; k++) {
		if (weights[k] > 0.0) {
			int b = int(bones[k]);
			sum += weights[k] * vec3(
					dot(texelFetch(bone_data, ivec2(b, 0), 0), h),
					dot(texelFetch(bone_data, ivec2(b, 1), 0), h),
					dot(texelFetch(bone_data, ivec2(b, 2), 0), h));
			total += weights[k];
		}
	}
	return total > 0.0 ? sum / total : p;
}

void living_deform(inout vec3 vertex, inout vec3 normal, uvec4 bones, vec4 weights, vec4 info) {
	vec3 still = vertex;
	if (info.g > 0.0) {
		float bend = texelFetch(bone_data, ivec2(int(info.b + 0.5), 3), 0).r;
		ivec2 joint = ivec2(int(info.b + 0.5), 4);
		vec3 from = texelFetch(bone_data, joint, 0).xyz;
		vec3 bone = texelFetch(bone_data, joint + ivec2(0, 1), 0).xyz - from;
		float along = clamp(dot(vertex - from, bone) / max(dot(bone, bone), 1e-8), 0.0, 1.0);
		vec3 out_from_bone = vertex - from - bone * along;
		// Away from the bone and not along the normal: a tuft of fur moves out whole
		// instead of inflating, and the two sides of a seam stay together.
		vertex += out_from_bone / max(length(out_from_bone), 1e-5)
				* (info.g * min(bend / 1.6, 1.0) * info.a * muscle_amount);
	}
	if (info.r > 0.0) {
		vec3 moved = living_moved(still, bones, weights);
		// Never past the lagged pose: further out, neighbouring bones pull apart.
		float give = min(info.r * flesh_amount, 1.0);
		vertex += (moved - still) * give;
		// The light follows the swing.
		vec3 turned = living_moved(still + normal * 0.05, bones, weights) - moved;
		normal = normalize(mix(normal, normalize(turned), give));
	}
}
