// Dust that hangs behind a running foot (src/vfx/earth_kick.gd): one card per particle, a soft
// ragged wisp with no outline. It opens as it ages, wears away from its thin side and drifts with
// the shared wind. Sun, lamps and ambient light it; in the shade it is as dark as the ground.
// Cost per fragment: two reads of one noise.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
// Particle lifetime in seconds.
uniform float life_time = 0.95;

varying flat float v_life;
varying flat vec4 v_turn; // cosine and sine of the card, then its place in the noise
varying vec4 v_tint;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	float seed = fract(float(INSTANCE_ID) * 0.6180339 + 0.17);
	float angle = seed * 6.283 + (seed - 0.5) * v_life * 1.6;
	v_turn = vec4(cos(angle), sin(angle), seed * 5.3, seed * 9.7);
	// The ramp holds colours as seen on screen.
	v_tint = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 centre = MODEL_MATRIX[3].xyz;
	centre += vec3(wind_field.x, 0.0, wind_field.y) * wind_field.z * 0.7 * v_life * life_time;
	// The wisp rests on the ground instead of being sliced by it.
	centre.y += size * 0.26;
	mat4 facing = mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2], vec4(centre, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * facing;
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	vec2 q = mat2(v_turn.xy, vec2(-v_turn.y, v_turn.x)) * p;
	float broad = texture(flow_noise, q * 0.16 + v_turn.zw).r;
	float fine = texture(flow_noise, q * 0.43 + v_turn.wz + vec2(0.0, v_life * 0.12)).r;
	float grain = broad * 0.65 + fine * 0.35;
	float reach = length(p + (vec2(broad, fine) - 0.5) * 0.7);
	float body = 1.0 - smoothstep(0.1, 0.92, reach);
	float worn = mix(0.05, 0.55, v_life);
	float alpha = smoothstep(worn, worn + 0.8, body * (0.55 + grain));
	// Nothing may reach the edge of the card, and the foot of the wisp melts into the ground.
	alpha *= (1.0 - smoothstep(0.7, 1.0, max(abs(p.x), abs(p.y)))) * smoothstep(-0.8, -0.2, p.y);
	alpha *= v_tint.a;
	if (alpha < 0.004) {
		discard;
	}
	NORMAL = normalize(vec3(p * 0.8, 0.75));
	ALBEDO = v_tint.rgb * mix(0.85, 1.12, clamp(grain + p.y * 0.25, 0.0, 1.0));
	ALPHA = alpha;
	ROUGHNESS = 1.0;
}

void light() {
	// Light goes through dust: the side away from the sun is only a little darker.
	float t = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	float reach = LIGHT_IS_DIRECTIONAL ? ATTENUATION : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * mix(0.6, 1.1, t) * reach * (1.0 / PI);
}
