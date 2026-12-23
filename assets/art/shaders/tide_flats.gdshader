// Wet sand, tide pools and rivulets on the flats left by the ebb (Narrows, concept 09).
// Everything comes from world position and height, so the mesh needs no UVs.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float sea = 10.0;
uniform vec3 wet_color : source_color = vec3(0.40, 0.30, 0.30);
uniform vec3 damp_color : source_color = vec3(0.68, 0.52, 0.39);
uniform vec3 pool_shallow : source_color = vec3(0.30, 0.80, 0.80);
uniform vec3 pool_deep : source_color = vec3(0.04, 0.42, 0.56);
uniform vec3 foam_color : source_color = vec3(0.96, 0.98, 0.94);

varying vec3 world;

float n(vec2 at) {
	return texture(noise, at).r;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = world.xz;
	float up = world.y - sea;
	vec2 warp = vec2(n(at * 0.021), n(at * 0.021 + vec2(0.37, 0.71))) - 0.5;
	vec2 bent = at + warp * 7.0;
	float broad = n(bent * 0.009);
	float small = n(bent * 0.031 + vec2(0.13, 0.57));
	float grain = n(at * 0.23);

	// low ground holds water: the field crosses its threshold more often near the sea
	float low = 1.0 - smoothstep(0.30, 0.80, up);
	float field = broad * 0.45 + small * 0.55 + low * 0.10 - 0.69 + (grain - 0.5) * 0.035;
	// many small round pools between the large ones
	float dots = n(bent * 0.085 + vec2(0.71, 0.31)) + low * 0.06 - 0.79;
	field = max(field, dots * 0.8);
	float soft = max(fwidth(field), 0.004);
	float holds = smoothstep(0.02, 0.10, up) * low;

	// rivulets: thin winding lines where a stretched noise crosses its middle value
	float run = abs(n(vec2(bent.x * 0.012, bent.y * 0.034) + warp * 0.12) - 0.52);
	float stream = (1.0 - smoothstep(0.006, 0.014, run)) * smoothstep(0.45, 0.62, n(at * 0.008 + vec2(0.8, 0.2))) * holds;

	float pool = max(smoothstep(-soft, soft, field) * smoothstep(0.05, 0.3, holds), stream);
	float ring = smoothstep(-0.075, -0.004, field) * (1.0 - pool) * smoothstep(0.05, 0.3, holds);
	float foam = (1.0 - smoothstep(0.002, 0.009, abs(field))) * smoothstep(0.1, 0.5, holds)
			* smoothstep(0.40, 0.62, n(at * 0.11 + vec2(TIME * 0.006, 0.0)));
	// the last wash of the sea on the edge of the shore
	float edge = up - 0.05 - (small - 0.5) * 0.16;
	float wash = (1.0 - smoothstep(0.008, 0.030, abs(edge))) * smoothstep(0.35, 0.60, n(at * 0.09 - vec2(0.0, TIME * 0.008)));

	float wet = max(ring, 1.0 - smoothstep(0.08, 0.42, up + (broad - 0.5) * 0.5));
	float damp = smoothstep(0.44, 0.66, n(bent * 0.017 + vec2(0.61, 0.09))) * (1.0 - wet);
	// ripple marks the water combed into the sand
	float comb = smoothstep(0.55, 1.0, sin(bent.x * 5.2 + warp.y * 26.0)) * smoothstep(0.45, 0.65, small) * (1.0 - pool);

	vec3 sand = mix(damp_color, wet_color, wet);
	sand *= 1.0 - comb * 0.16 + (grain - 0.5) * 0.22;
	float cover = max(max(wet * 0.68, damp * 0.42), comb * 0.22);

	float depth = max(smoothstep(0.0, 0.09, field), stream * 0.35);
	vec3 water = mix(pool_shallow, pool_deep, depth);
	// cloud light lying on still water
	water = mix(water, foam_color, smoothstep(0.62, 0.78, n(at * 0.047 + vec2(0.29, 0.83))) * 0.35);

	vec3 color = mix(sand, water, pool);
	color = mix(color, foam_color, max(foam * 0.9, wash * 0.85));
	float alpha = max(max(cover, pool * (0.90 + depth * 0.08)), max(foam * 0.85, wash * 0.75));
	float fade = smoothstep(-0.10, 0.0, up) * (1.0 - smoothstep(0.85, 1.10, up));

	ALBEDO = color;
	ALPHA = alpha * fade;
	ROUGHNESS = mix(mix(0.85, 0.28, wet), 0.20, pool);
	SPECULAR = 0.3;
	vec2 ripple = vec2(n(at * 0.19 + TIME * vec2(0.011, 0.004)), n(at * 0.17 - TIME * vec2(0.006, 0.009))) - 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(ripple.x * 0.22 * pool, 1.0, ripple.y * 0.22 * pool)), 0.0)).xyz);
	// glitter on the pools, the same sparkle the sea throws
	float spark = n(at * 0.9 + TIME * vec2(0.02, 0.013)) * n(at * 0.83 - TIME * vec2(0.014, 0.021));
	EMISSION = foam_color * smoothstep(0.58, 0.66, spark) * pool * fade * 0.9;
}
