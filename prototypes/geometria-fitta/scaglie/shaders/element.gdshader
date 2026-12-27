// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode cull_disabled;
// One element: bent on the skin beneath, leaning on the next row, rising out of the surface.

#include "res://shaders/shared.gdshaderinc"

uniform sampler2D shape_map : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float own_colour = 0.55;
uniform float rest_tilt = 0.12;
uniform float flex = 0.75;
// Depth under the skin from which an element starts, in lengths.
uniform float sink = 0.03;
// Alpha > 0: paints the mesh in use, to look at the choice of the card.
uniform vec4 level_tint = vec4(0.0);

varying flat vec4 uv_frame;
varying flat vec2 uv_root;
varying flat vec4 form; // aspect, lift, slope for the light, grown
varying vec2 place;

void vertex() {
	float grown = COLOR.r;
	float morph = COLOR.g;
	float tilt = COLOR.b;
	float aspect = floor(COLOR.a) / 256.0;
	float lift = fract(COLOR.a) * 16.0;
	vec2 bend = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.y));
	uv_root = unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.x));
	uv_frame = vec4(unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.z)), unpackHalf2x16(floatBitsToUint(INSTANCE_CUSTOM.w)));
	form = vec4(aspect, lift, mix(rest_tilt * lift, tilt, grown), grown);

	vec3 p = mix(VERTEX, CUSTOM0.xyz, morph);
	place = vec2(p.x + 0.5, p.z);
	// A stiff element does not follow a surface that falls away; it cannot enter one that rises.
	vec2 follow = mix(bend, bend * mix(vec2(flex), vec2(1.0), lessThan(bend, vec2(0.0))), grown);
	float height = grown * (p.y * lift + tilt * p.z) - (1.0 - grown) * sink;
	height -= 0.5 * (follow.x * p.z * p.z + follow.y * p.x * p.x);
	VERTEX = vec3(p.x * aspect, height, p.z);
	vec3 along = normalize(vec3(0.0, -bend.x * p.z, 1.0));
	vec3 across = normalize(vec3(1.0, -bend.y * p.x / aspect, 0.0));
	NORMAL = normalize(cross(along, across));
	TANGENT = across;
	BINORMAL = along;
}

void fragment() {
	vec4 shape = texture(shape_map, place);
	vec4 bent = element_normal(shape.rgb, form.x, form.y, form.z);
	vec3 up = FRONT_FACING ? NORMAL : -NORMAL;
	vec3 n = normalize(TANGENT * bent.x + up * bent.y + BINORMAL * bent.z);
	NORMAL = FRONT_FACING ? n : -n;
	vec2 at = uv_root + uv_frame.xy * place.y + uv_frame.zw * (place.x - 0.5);
	vec2 wide = max(abs(uv_frame.xy), abs(uv_frame.zw)) * 0.5;
	vec3 skin = texture(host_colour, at).rgb;
	vec3 own = textureGrad(host_colour, uv_root + uv_frame.xy * 0.7, vec2(wide.x, 0.0), vec2(0.0, wide.y)).rgb;
	ALBEDO = mix(skin, own, own_colour * form.w) * mix(1.0, shape.a, cavity);
	AO = shape.a;
	ROUGHNESS = widen(base_roughness, bent.w);
	SPECULAR = 0.4;
	ALBEDO = mix(ALBEDO, level_tint.rgb, level_tint.a);
}
