// Wet sand, tide pools and rivulets on the flats left by the ebb (Narrows, concept 09).
// Everything comes from world position and height, so the mesh needs no UVs.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, specular_disabled, diffuse_lambert;

// four unrelated noises, one per channel: one fetch serves several uses
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float sea = 10.0;
uniform vec3 wet_color : source_color = vec3(0.37, 0.29, 0.23);
uniform vec3 damp_color : source_color = vec3(0.68, 0.52, 0.39);
uniform vec3 pool_shallow : source_color = vec3(0.38, 0.77, 0.75);
uniform vec3 pool_deep : source_color = vec3(0.07, 0.41, 0.54);
// still water gives back the sky when seen low
uniform vec3 sky_color : source_color = vec3(0.50, 0.82, 0.93);
uniform vec3 foam_color : source_color = vec3(0.93, 0.95, 0.90);
// beyond these distances from the camera the skin thins out and is gone (m)
uniform float fade_from = 95.0;
uniform float fade_to = 135.0;

varying vec3 world;
varying float slope;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	slope = length(NORMAL.xz) / max(NORMAL.y, 0.05);
}

void fragment() {
	vec2 at = world.xz;
	float up = world.y - sea;
	float fade = smoothstep(-0.10, 0.0, up) * (1.0 - smoothstep(0.85, 1.10, up))
			* (1.0 - smoothstep(fade_from, fade_to, length(VERTEX)));
	// before any texture or light: most of the far ground ends here
	if (fade < 0.01) {
		discard;
	}
	vec2 warp = texture(noise, at * 0.021).rg - 0.5;
	vec2 bent = at + warp * 7.0;
	float broad = texture(noise, bent * 0.009).b;
	vec4 near = texture(noise, bent * 0.031);
	float small = near.r;
	float grain = texture(noise, at * 0.23).a;

	// low ground holds water: the field crosses its threshold more often near the sea
	float low = 1.0 - smoothstep(0.30, 0.80, up);
	float field = broad * 0.45 + small * 0.55 + low * 0.10 - 0.645 + (grain - 0.5) * 0.05;
	// many small round pools between the large ones
	float dots = texture(noise, bent * 0.085).g + low * 0.06 - 0.74;
	field = max(field, dots * 0.8);
	float soft = fwidth(field) + 0.004;
	float holds = smoothstep(0.02, 0.10, up) * low;

	// rivulets: thin winding lines where a stretched noise crosses its middle value
	float run = abs(texture(noise, vec2(bent.x * 0.012, bent.y * 0.034) + warp * 0.12).b - 0.52);
	float stream = (1.0 - smoothstep(0.003, 0.010, run)) * smoothstep(0.45, 0.62, near.a) * holds;

	float open_water = smoothstep(0.05, 0.3, holds);
	float pool = max(smoothstep(-soft, soft, field) * open_water, stream * 0.8);
	float ring = smoothstep(-0.075, -0.004, field) * (1.0 - pool) * open_water;
	vec2 froth = texture(noise, at * 0.11 + vec2(TIME * 0.006, 0.0)).rb;
	float foam = (1.0 - smoothstep(0.001, 0.008, abs(field))) * smoothstep(0.1, 0.5, holds)
			* smoothstep(0.50, 0.70, froth.x);
	// the last wash of the sea on the edge of the shore
	float edge = up - 0.05 - (small - 0.5) * 0.16;
	float wash = (1.0 - smoothstep(0.006, 0.028, abs(edge))) * smoothstep(0.40, 0.66, froth.y);
	// lace of foam along the waterline: its width follows the noise and not the height, so a steep
	// bank gets it too and the straight edges of the 1 m terrain grid do not show
	float reach = up / max(slope, 0.03);
	float lap = 0.15 + small * 1.5;
	float lace = (1.0 - smoothstep(0.02, 0.26, abs(reach - lap))) * smoothstep(0.34, 0.58, froth.y);
	float spume = (1.0 - smoothstep(lap * 0.5, lap, reach)) * smoothstep(0.42, 0.62, froth.x) * 0.7;
	wash = max(wash, max(lace, spume) * step(0.0, up));

	float wet = max(ring, 1.0 - smoothstep(0.08, 0.42, up + (broad - 0.5) * 0.5));
	float damp = smoothstep(0.44, 0.66, near.b) * (1.0 - wet);
	// ripple marks the water combed into the sand
	float comb = smoothstep(0.55, 1.0, sin(bent.x * 5.2 + warp.y * 26.0)) * smoothstep(0.45, 0.65, small) * (1.0 - pool);

	float cover = max(max(wet * 0.68, damp * 0.42), comb * 0.20);
	float depth = smoothstep(0.0, 0.11, field);
	// clear at the rim, where the sand shows through, fuller in the middle
	float alpha = max(max(cover, pool * (0.74 + depth * 0.22)), max(foam * 0.55, wash * 0.65)) * fade;
	if (alpha < 0.02) {
		discard;
	}

	vec3 sand = mix(damp_color, wet_color, wet);
	sand *= 1.0 - comb * 0.16 + (grain - 0.5) * 0.22;
	vec3 water = mix(pool_shallow, pool_deep, depth) * (0.90 + grain * 0.20);
	float glint = 0.0;
	vec3 up_normal = vec3(0.0, 1.0, 0.0);
	if (pool > 0.01) {
		vec4 a = texture(noise, at * 0.19 + TIME * vec2(0.011, 0.004));
		vec4 b = texture(noise, at * 0.83 - TIME * vec2(0.014, 0.021));
		// cloud light lying on still water, and the sand seen through it
		water = mix(water, foam_color, smoothstep(0.60, 0.80, a.g) * 0.28);
		water = mix(water, sand, (1.0 - depth) * smoothstep(0.45, 0.75, a.a) * 0.3);
		up_normal = normalize(vec3((a.r - 0.5) * 0.22, 1.0, (a.b - 0.5) * 0.22));
		// glitter on the pools, the same sparkle the sea throws
		glint = smoothstep(0.58, 0.66, b.r * a.r * 1.0 + (b.g - 0.5) * 0.3) * pool;
	}

	vec3 color = mix(sand, water, pool);
	color = mix(color, foam_color, max(foam * 0.6, wash * 0.7));

	// water, not paint: the sky lies on it at a low angle and the bank darkens its rim
	float mirror = pow(1.0 - clamp(dot(normalize((VIEW_MATRIX * vec4(up_normal, 0.0)).xyz), VIEW), 0.0, 1.0), 4.0);
	color = mix(color, sky_color, pool * mirror * smoothstep(0.42, 0.62, broad + small - 0.5) * 0.75);
	float lip = smoothstep(-soft, soft, field) * (1.0 - smoothstep(0.008, 0.028, field)) * open_water;
	color = mix(color, wet_color * 0.75, lip * 0.65);
	alpha = max(alpha, lip * 0.7 * fade);

	ALBEDO = color;
	ALPHA = alpha;
	ROUGHNESS = mix(mix(0.85, 0.35, wet), 0.22, pool);
	NORMAL = normalize((VIEW_MATRIX * vec4(up_normal, 0.0)).xyz);
	EMISSION = foam_color * glint * fade * 0.8;
}
