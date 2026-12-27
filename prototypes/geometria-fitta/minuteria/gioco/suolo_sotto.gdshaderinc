// PROTOTYPE - NOT FOR PRODUCTION
// The colour of the drawn ground at a place of the world (baked by TerrenoVero).
uniform sampler2D ground_colour : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 ground_window; // x and z of its corner, 1 / side

vec3 ground_under(vec2 at, float level) {
	return textureLod(ground_colour, (at - ground_window.xy) * ground_window.z, level).rgb;
}
