shader_type sky;
// A true sky of Poly Haven behind and over a tank. What is brighter than `ceiling` is the sun or the
// moon: a light of its own does it, or every ripple would throw it back twice.

uniform sampler2D photo : filter_linear, repeat_enable;
// Column of the photo (0-1) that stands to the north.
uniform float turn = 0.0;
uniform float gain = 1.0;
uniform float ceiling = 10.0;

void sky() {
	vec2 at = vec2(atan(EYEDIR.x, -EYEDIR.z) / TAU + turn, acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI);
	vec3 seen = textureLod(photo, at, 0.0).rgb * gain;
	float bright = dot(seen, vec3(0.2126, 0.7152, 0.0722));
	COLOR = seen * min(1.0, ceiling / max(bright, 0.0001));
}
