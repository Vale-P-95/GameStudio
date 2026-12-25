// Leaves, twigs and tufts. Thin things let light through.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "forma.gdshaderinc"

uniform int family = 1; // 1 leaves, 2 twigs, 3 tufts

void vertex() {
	v_who = INSTANCE_CUSTOM.xz + vec2(0.5, 0.0);
	v_spot = shape_vertex(VERTEX_ID, INSTANCE_CUSTOM, VERTEX, NORMAL);
}

void fragment() {
	float chance = v_who.y;
	float across = abs(v_spot.y - 0.5) * 2.0;
	vec3 paint;
	if (family == 1) {
		vec3 russet = vec3(0.50, 0.235, 0.105);
		vec3 ochre = vec3(0.66, 0.44, 0.17);
		vec3 umber = vec3(0.34, 0.215, 0.125);
		vec3 olive = vec3(0.41, 0.39, 0.17);
		float pick = chance * 4.0;
		paint = mix(russet, ochre, smoothstep(0.3, 1.2, pick));
		paint = mix(paint, umber, smoothstep(1.4, 2.4, pick));
		paint = mix(paint, olive, smoothstep(3.3, 3.8, pick));
		paint *= 0.82 + 0.36 * fract(chance * 17.0);
		// Drier towards the edge; the midrib is a raised thread.
		paint *= mix(1.10, 0.78, across * across * 0.7 + 0.3 * shape_noise(v_spot.xy * vec2(9.0, 5.0) + chance * 40.0));
		paint = mix(paint, vec3(0.70, 0.55, 0.32), (1.0 - smoothstep(0.03, 0.10, across)) * 0.45);
		BACKLIGHT = paint * 0.35;
		ROUGHNESS = 0.72;
		if (!FRONT_FACING) {
			paint = mix(paint, vec3(0.55, 0.44, 0.30), 0.35);
		}
	} else if (family == 2) {
		paint = mix(vec3(0.27, 0.185, 0.125), vec3(0.46, 0.36, 0.26), chance);
		paint *= 0.85 + 0.3 * shape_noise(v_spot.xy * vec2(26.0, 6.0) + chance * 30.0);
		ROUGHNESS = 0.9;
	} else {
		bool moss = v_who.x >= 4.0;
		paint = moss ? mix(vec3(0.24, 0.29, 0.085), vec3(0.42, 0.44, 0.15), chance)
				: mix(vec3(0.17, 0.30, 0.095), vec3(0.29, 0.40, 0.14), chance);
		// The pale chevron of clover, the pale tip of the shoots.
		float mark = moss ? (1.0 - v_spot.x) * 0.5 : (1.0 - smoothstep(0.05, 0.13, abs(v_spot.x - 0.52 + across * 0.12)));
		paint = mix(paint, vec3(0.52, 0.56, 0.30), mark * 0.4);
		paint *= mix(0.55, 1.05, smoothstep(0.0, 0.42, v_spot.z));
		BACKLIGHT = paint * 0.5;
		ROUGHNESS = 0.7;
	}
	ALBEDO = paint;
	SPECULAR = 0.25;
	AO = mix(0.5, 1.0, smoothstep(0.0, family == 3 ? 0.4 : 0.12, v_spot.z));
	AO_LIGHT_AFFECT = 0.3;
}
