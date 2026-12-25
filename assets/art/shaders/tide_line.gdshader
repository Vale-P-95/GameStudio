// The wash of the sea on the beaches of the Narrows (NarrowsTideFlats): clear water running up the
// sand, a thread of foam where it stops, and the dark wet band it leaves behind.
// The sheet lies over sea and ground. It is opaque where the flat sea cuts the ground, so that
// the straight sides of the terrain grid never show, and thins out both ways.
// UV: height over the sea (m), as it is and softened. UV2.x: slope of the softened ground.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, diffuse_lambert;

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float sand_metres = 5.0;
// what the water does to the colour of the sand
uniform vec3 wet_tint = vec3(0.38, 0.47, 0.47);
uniform vec3 shallow_color : source_color = vec3(0.30, 0.62, 0.60);
uniform vec3 foam_color : source_color = vec3(0.95, 0.97, 0.93);
// beyond these distances from the camera the sheet thins out and is gone (m)
uniform float fade_from = 170.0;
uniform float fade_to = 240.0;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = world.xz;
	// metres from the water line along the slope, positive on land
	float away = UV.y / max(UV2.x, 0.07);
	vec4 broad = texture(noise, at * 0.031);
	vec4 fine = texture(noise, at * 0.17);
	float edge = away + (broad.r - 0.5) * 3.2 + (fine.g - 0.5) * 0.9;
	// the wash comes and goes, each stretch of shore in its own time
	edge += sin(TIME * 0.7 + broad.g * 14.0) * 0.10;
	// where the beach meets the foot of the cliff the ground climbs at once: the wash stays below
	edge += smoothstep(0.10, 0.32, UV.x) * 3.0;
	// not from the derivatives, which draw a hatching on the steps of the noise texture
	float soft = 0.025 + length(VERTEX) * 0.003;

	float film = 1.0 - smoothstep(0.35 - soft, 0.35 + soft, edge);
	float wet = 1.0 - smoothstep(0.7, 2.3, edge + (fine.b - 0.5) * 1.2);
	float cut = 1.0 - smoothstep(0.02, 0.07, abs(UV.x));

	vec4 lace = texture(noise, at * 0.41 + vec2(TIME * 0.008, 0.0));
	// the thread of foam at the end of the wash, thicker and thinner, open here and there
	float width = 0.04 + 0.10 * smoothstep(0.40, 0.70, broad.b);
	float foam = film * smoothstep(0.35 - width - soft, 0.35 - width * 0.4, edge);
	foam *= smoothstep(0.34, 0.50, lace.r);
	// what is left of the wave before
	float old = 1.0 - smoothstep(0.01, 0.06 + soft, abs(edge + 0.75 + (lace.g - 0.5) * 0.9));
	foam = max(foam, old * smoothstep(0.50, 0.66, lace.b) * 0.4);

	vec3 ground = texture(sand, at / sand_metres).rgb;
	vec3 damp = ground * mix(vec3(0.76, 0.80, 0.80), wet_tint, wet);
	// the bed is lost to the eye as the water gets deeper
	float under = 1.0 - smoothstep(-1.9, 0.35, edge);
	vec3 water = mix(ground * wet_tint * 1.15, shallow_color * (0.86 + 0.28 * lace.a), 0.34 + under * 0.60);
	vec3 color = mix(mix(damp, water, film), foam_color, foam);

	float out_at_sea = smoothstep(-4.4, -1.0, edge) * smoothstep(-1.2, -0.30, UV.x);
	float on_land = wet * mix(0.95, 0.55, smoothstep(0.15, 1.1, away));
	float alpha = max(mix(on_land, out_at_sea * 0.95, film), cut * 0.95);
	alpha = max(alpha, foam * 0.9 * film);
	alpha *= 1.0 - smoothstep(0.9, 1.6, UV2.x);  // no sand on a rock wall
	alpha *= 1.0 - smoothstep(fade_from, fade_to, length(VERTEX));
	if (alpha < 0.01) {
		discard;
	}
	ALBEDO = color;
	ALPHA = alpha;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
