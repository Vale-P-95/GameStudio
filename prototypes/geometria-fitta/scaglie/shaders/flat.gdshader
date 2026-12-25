// PROTOTYPE - NOT FOR PRODUCTION
shader_type canvas_item;
render_mode blend_disabled, unshaded;
// Draws the elements at rest in the uv of the host: normal in the frame of the surface and sky.

#include "res://shaders/flat_form.gdshaderinc"

uniform sampler2D shape_map : filter_linear_mipmap, repeat_disable;
uniform float rest_tilt = 0.12;
varying vec2 place;
varying flat vec2 form;

void vertex() {
	place = VERTEX + vec2(0.5, 0.0);
	form = INSTANCE_CUSTOM.xy;
}

void fragment() {
	vec4 shape = texture(shape_map, place);
	vec4 n = element_normal(shape.rgb, form.x, form.y, rest_tilt * form.y);
	COLOR = vec4(n.xyz * n.w * 0.5 + 0.5, shape.a);
}
