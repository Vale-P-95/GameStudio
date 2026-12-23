// Skid dust for SkidDust (src/vfx/skid_dust.gd): one card per particle. Most are lumpy painted
// puffs, lit as little volumes, flat where they roll on the ground and torn apart as they age;
// every fourth one is a spatter of grit. They rise from the ground and ride the shared wind.
// Cost per fragment: one noise read.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D flow_noise : filter_linear, repeat_enable;
// Particle lifetime in seconds.
uniform float life_time = 0.6;

varying flat float v_life;
varying flat float v_seed;
varying flat float v_grit;
varying vec4 v_tint;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = fract(float(INSTANCE_ID) * 0.6180339);
	v_grit = INSTANCE_ID % 4 == 3 ? 1.0 : 0.0;
	// The ramp holds colours as seen on screen.
	v_tint = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 centre = MODEL_MATRIX[3].xyz;
	centre += vec3(wind_field.x, 0.0, wind_field.y) * wind_field.z * 0.7 * v_life * life_time;
	// A puff sits on the ground instead of being sliced by it.
	centre.y += size * (0.1 + v_grit * 0.3 * sin(v_life * 3.14159));
	mat4 facing = mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2], vec4(centre, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * facing;
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	float n = texture(flow_noise, UV * 0.5 + vec2(v_seed * 3.1, v_seed * 7.3)).r;
	vec3 normal;
	float alpha;
	vec3 paint = v_tint.rgb;
	if (v_grit > 0.5) {
		// Three small clods, thrown together.
		vec2 turn = vec2(cos(v_seed * 6.283), sin(v_seed * 6.283));
		vec2 q = p + vec2(n - 0.5) * 0.2;
		float clod = min(
			min(length(q - turn * 0.38) - 0.14, length(q + turn * 0.3) - 0.1),
			length(q - turn.yx * vec2(0.35, -0.35)) - 0.08
		);
		alpha = (1.0 - smoothstep(-0.03, 0.03, clod)) * min(v_tint.a * 2.0, 1.0);
		normal = vec3(0.0, 0.6, 0.8);
		paint *= 0.55;
	} else {
		vec2 q = p + vec2(n - 0.5, 0.5 - n) * 0.32;
		vec2 centres[3] = { vec2(-0.27, -0.1), vec2(0.28, -0.14), vec2(v_seed * 0.3 - 0.15, 0.2) };
		float radii[3] = { 0.44, 0.4, 0.48 };
		float height = 0.0;
		float cover = -1.0;
		normal = vec3(0.0, 0.0, 0.05);
		for (int i = 0; i < 3; i++) {
			vec2 d = (q - centres[i]) / radii[i];
			float inside = 1.0 - dot(d, d);
			cover = max(cover, inside);
			if (inside > 0.0) {
				float z = sqrt(inside) * radii[i];
				if (z > height) {
					height = z;
					normal = vec3(d, sqrt(inside) + 0.15);
				}
			}
		}
		float tear = smoothstep(0.1, 1.0, v_life);
		alpha = smoothstep(0.0, 0.35, cover + (n - 0.5) * (0.8 + tear) - tear * 0.35) * v_tint.a * 0.8;
		// Flat foot, and nothing may reach the edge of the card.
		alpha *= smoothstep(-0.62, -0.3, p.y) * (1.0 - smoothstep(0.82, 1.0, max(abs(p.x), p.y)));
		paint *= mix(0.62, 1.14, clamp(p.y * 0.7 + 0.45 + (n - 0.5) * 0.6, 0.0, 1.0));
	}
	if (alpha < 0.01) {
		discard;
	}
	NORMAL = normalize(normal);
	ALBEDO = paint;
	ALPHA = alpha;
	ROUGHNESS = 1.0;
	// Enough of its own colour left to be seen at night.
	EMISSION = paint * 0.04;
}

void light() {
	float t = smoothstep(0.4, 0.7, dot(NORMAL, LIGHT) * 0.5 + 0.5);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * mix(vec3(0.32, 0.3, 0.38), vec3(1.1, 1.02, 0.9), t) * reach * (1.0 / PI);
}
