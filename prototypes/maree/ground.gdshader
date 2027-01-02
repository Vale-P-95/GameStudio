shader_type spatial;
// Grey matter: darker where the sea has just been, a little darker in the band between low and high.
uniform vec3 tint : source_color = vec3(0.6);
uniform float sea_level = -0.4;
uniform float low = -1.47;
uniform float high = 0.67;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float band = smoothstep(low - 0.05, low, world.y) * (1.0 - smoothstep(high, high + 0.05, world.y));
	float wet = 1.0 - smoothstep(0.0, 0.12, world.y - sea_level);
	ALBEDO = tint * (1.0 - 0.18 * band) * (1.0 - 0.3 * wet);
	ROUGHNESS = 0.9;
}
