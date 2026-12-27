// PROTOTYPE - NOT FOR PRODUCTION
// Shared wind for everything that moves with it (foliage, its ink outline, water).
// `wind_field` is set by WindField: xy = direction on world XZ (normalised), z = strength
// multiplier, w = gust 0..1. One source of truth, so leaves, ripples and clouds agree.
global uniform vec4 wind_field;

float wind_hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// World-space offset of a vertex of a plant rooted at `origin`. `weight` is 0 at the root and
// 1 at the tip, `amplitude` the sway of the tip in metres at strength 1.
vec3 wind_offset(vec3 origin, vec3 world, float weight, float amplitude, float time) {
	vec2 dir = wind_field.xy;
	float phase = dot(origin.xz, vec2(0.37, 0.61)) + wind_hash(floor(origin.xz * 3.0)) * 6.283;
	// Gusts travel across the land along the wind.
	float gust = sin(dot(origin.xz, dir) * 0.11 - time * 1.3) * 0.5 + 0.5;
	gust *= wind_field.w;
	float sway = sin(time * 1.6 + phase) * 0.6 + sin(time * 3.7 + phase * 1.7) * 0.25;
	float push = amplitude * wind_field.z * (0.35 + sway * 0.5 + gust);
	float flutter = sin(time * 9.0 + dot(world, vec3(4.1, 3.3, 5.7))) * amplitude * 0.12 * wind_field.z;
	vec3 offset = vec3(dir.x, 0.0, dir.y) * push * weight;
	offset += vec3(flutter, flutter * 0.5, -flutter) * weight;
	offset.y -= push * push * weight * 0.15;
	return offset;
}
