// A narrow running brook (src/levels/dressing/brook.gd): clear water over a wet bed, streaks that
// slide downstream, pale foam round the stones and on the small falls. UV.x runs across, UV.y downstream in metres;
// COLOR.r is how steep the water falls (0 flat, 1 waterfall).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 water_color : source_color = vec3(0.2, 0.39, 0.46);
uniform vec3 light_color : source_color = vec3(0.46, 0.65, 0.7);
uniform vec3 foam_color : source_color = vec3(0.93, 0.95, 0.9);
// Metres per second of the streaks on the flat; the falls run three times as fast.
uniform float flow_speed = 0.55;
// How much sky the still water mirrors: low under the trees of a forest.
uniform float mirror : hint_range(0.0, 1.0) = 1.0;
// How much of the bed shows through the calm water: low where the water is deep and dark.
uniform float clearness : hint_range(0.0, 1.0) = 0.6;
// 0 = solid rims of foam, 1 = thin threads that break up: a dark stream in a gorge.
uniform float threads : hint_range(0.0, 1.0) = 0.0;

// How much the two edges wander in and out: 0 keeps the ribbon straight.
uniform float ragged : hint_range(0.0, 1.0) = 0.0;
// How many strokes fit across, against a brook two metres wide: a rill a span wide wants few, or
// its paint is squeezed into tiny tiles.
uniform float strokes : hint_range(0.1, 1.0) = 1.0;

// The net of light that the ripples throw on the bed where the sun gets in.
uniform float caustics : hint_range(0.0, 1.0) = 0.25;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

// Sand and stones soaked with water give back this much of their dry colour.
const float SOAKED = 0.62;

varying float rest_y;

void vertex() {
	rest_y = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 part = smoothstep(vec2(0.0), vec2(1.0), fract(p));
	return mix(
		mix(hash(cell), hash(cell + vec2(1.0, 0.0)), part.x),
		mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), part.x),
		part.y
	);
}

void fragment() {
	float fall = COLOR.r;
	float wide = UV.x * strokes;
	float down = UV.y - TIME * flow_speed;
	float bend = noise(vec2(wide * 2.0, down * 0.8)) * 0.35;
	float streak = noise(vec2((wide + bend) * 7.0, down * mix(1.3, 0.5, fall)));
	// Far away the streaks are thinner than a pixel: their mean, or they shimmer.
	float far = clamp(fwidth(UV.y) * 1.6 - 0.15, 0.0, 1.0);
	streak = mix(streak, 0.5, far);
	float bank = abs(UV.x - 0.5) * 2.0;
	if (ragged > 0.0) {
		// Each side has its own bays and tongues, still where they are while the water runs.
		float side = step(0.5, UV.x) * 17.0;
		float bay = noise(vec2(side, UV.y * 2.3)) * 0.65 + noise(vec2(side + 5.0, UV.y * 6.1)) * 0.35;
		bank /= 1.0 - ragged * bay * 0.75;
	}
	// Broken rims of foam on the banks and behind the stones, whole sheets on the falls.
	float lace = noise(vec2(wide * 9.0, down * 2.6)) * 0.6 + noise(vec2(wide * 21.0, down * 6.0)) * 0.4;
	lace = mix(lace, 0.45, far);
	float foam = smoothstep(0.62, 0.95, bank * 0.72 + lace * 0.5) * 0.75;
	float net = noise(vec2(wide * 13.0 + bend * 6.0, down * 3.4)) * 0.65 + noise(vec2(wide * 31.0, down * 8.0)) * 0.35;
	float thread = 1.0 - smoothstep(0.02, 0.11, abs(net - 0.5));
	foam *= mix(1.0, thread * (1.0 - far) + 0.12, threads);
	foam = max(foam, smoothstep(0.70, 0.80, lace) * 0.35);
	foam = max(foam, smoothstep(0.2, 0.8, fall) * smoothstep(0.34, 0.66, streak * 0.6 + lace * 0.5) * 0.85);
	// Metres of water over what lies under this point: stones and banks come up through it.
	float raw = textureLod(depth_texture, SCREEN_UV, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	raw = raw * 2.0 - 1.0;
#endif
	vec4 bed = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	float column = max(rest_y - (INV_VIEW_MATRIX * vec4(bed.xyz / bed.w, 1.0)).y, 0.0);
	// The current breaks white where a stone or the bank stands just under it, on the flat only.
	float stone = (1.0 - smoothstep(0.005, 0.05, column)) * (1.0 - fall);
	foam = max(foam * mix(0.45, 1.0, fall), stone * smoothstep(0.46, 0.68, lace) * 0.6);
	// Colour of the water itself: it only tells where there is enough of it.
	vec3 col = mix(water_color, light_color, smoothstep(0.55, 0.78, streak) * 0.35);
	float murk = 1.0 - exp(-column * mix(14.0, 1.6, clamp(clearness, 0.0, 1.0)));
	// A spill is a thin clear sheet with white threads in it, never a slab of colour.
	murk = mix(murk, 0.22 + 0.3 * streak, fall);
	col = mix(col, light_color, 0.6 * fall);
	float soaked = mix(SOAKED, 0.88, fall);
	float cover = max(murk, foam);
	float light_net = 1.0 - smoothstep(0.0, 0.09, abs(net - 0.5));
	float veil = 1.0 - (1.0 - cover) * soaked;
	ALBEDO = mix(col, foam_color, foam / max(cover, 0.001)) * (cover / veil)
			+ light_color * light_net * caustics * (1.0 - cover) * (1.0 - far) * smoothstep(0.02, 0.12, column);
	ROUGHNESS = mix(mix(0.4, 0.08, mirror), 0.8, foam);
	SPECULAR = 0.5 * mirror;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((lace - 0.5) * 0.35, 0.0, (streak - 0.5) * 0.3, 0.0)).xyz);
	ALPHA = veil * smoothstep(1.0, 0.86, bank) * max(smoothstep(0.0, 0.025, column), fall);
}
