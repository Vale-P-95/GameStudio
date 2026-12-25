// PROTOTYPE - NOT FOR PRODUCTION
// Three-sided reading of the Floe surfaces that skips the sides weighing next to nothing: most
// pixels of a block face one way, so most need one read and not three. The gradients come from
// outside the branches, so the mip and the anisotropy stay those of a plain texture().
const float SIDE_SEEN = 0.004;

vec4 three_ways(sampler2D map, vec3 p, vec3 dx, vec3 dy, vec3 share) {
	vec4 sum = vec4(0.0);
	if (share.x > SIDE_SEEN) {
		sum += textureGrad(map, p.zy, dx.zy, dy.zy) * share.x;
	}
	if (share.y > SIDE_SEEN) {
		sum += textureGrad(map, p.xz, dx.xz, dy.xz) * share.y;
	}
	if (share.z > SIDE_SEEN) {
		sum += textureGrad(map, p.xy, dx.xy, dy.xy) * share.z;
	}
	return sum;
}

// The bend of the surface asked by a normal map laid from three sides.
vec3 three_bumps(sampler2D map, vec3 p, vec3 dx, vec3 dy, vec3 share) {
	vec3 bump = vec3(0.0);
	if (share.x > SIDE_SEEN) {
		vec2 side = textureGrad(map, p.zy, dx.zy, dy.zy).rg - 0.5;
		bump += vec3(0.0, side.g, side.r) * share.x;
	}
	if (share.z > SIDE_SEEN) {
		vec2 front = textureGrad(map, p.xy, dx.xy, dy.xy).rg - 0.5;
		bump += vec3(front.r, front.g, 0.0) * share.z;
	}
	if (share.y > SIDE_SEEN) {
		vec2 top = textureGrad(map, p.xz, dx.xz, dy.xz).rg - 0.5;
		bump += vec3(top.r, 0.0, top.g) * share.y;
	}
	return bump;
}
