// Painted storybook sky (design/art/stillmere-bibbia-visiva.md section 7, decision of 21/12/2026).
// Gradient from the light preset, a soft sun halo in the haze and two layers of slow,
// cream clouds with three painted tones. No raymarching: the clouds are two noise lookups
// projected on a flat dome, so the cost stays a few texture reads per sky pixel.
shader_type sky;
render_mode use_debanding;

uniform vec3 sky_top_color : source_color = vec3(0.56, 0.71, 0.8);
uniform vec3 sky_horizon_color : source_color = vec3(0.95, 0.89, 0.75);
uniform vec3 ground_color : source_color = vec3(0.55, 0.58, 0.52);
// Exponent of the gradient: higher keeps the pale horizon band thinner.
uniform float horizon_curve : hint_range(0.1, 4.0) = 0.7;
uniform vec3 sun_glow_color : source_color = vec3(1.0, 0.85, 0.66);
uniform float sun_glow_size : hint_range(0.0, 1.0) = 0.35;
uniform float sun_glow_strength : hint_range(0.0, 2.0) = 0.6;
uniform float sun_disc_size : hint_range(0.0, 0.1) = 0.005;

uniform sampler2D cloud_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 cloud_light_color : source_color = vec3(0.98, 0.94, 0.86);
uniform vec3 cloud_shade_color : source_color = vec3(0.62, 0.66, 0.68);
// 0 = clear sky, 1 = fully overcast.
uniform float cloud_coverage : hint_range(0.0, 1.0) = 0.5;
uniform float cloud_softness : hint_range(0.01, 0.5) = 0.18;
uniform float cloud_scale = 0.12;
// Drift speed on the dome; the direction is the land's one wind (`wind_field`).
uniform float cloud_speed = 0.0063;
global uniform vec4 wind_field;
// How much the cloud edges are dragged into brush strokes (0 = smooth noise).
uniform float brush_strength : hint_range(0.0, 1.0) = 0.6;
// How many painted tones the clouds use (3 = light, middle, shadow).
uniform float cloud_tones : hint_range(1.0, 8.0) = 3.0;
uniform float cloud_opacity : hint_range(0.0, 1.0) = 0.9;
// Tall heaps of cloud standing on the horizon, as in the concepts (0 none). Only by day.
uniform float cumulus : hint_range(0.0, 1.0) = 0.8;
// 0 = day, 1 = deep night: stars and a moon disc instead of the sun.
uniform float night_amount : hint_range(0.0, 1.0) = 0.0;
// How much larger than the sun's disc the moon is drawn (1 = the same).
uniform float moon_size : hint_range(1.0, 8.0) = 1.0;
uniform float star_density : hint_range(0.0, 0.1) = 0.032;

// `wind` is the direction on the ground. Minus: the pattern then travels downwind.
float cloud_density(vec2 uv, vec2 wind, float t) {
	vec2 drift = wind * cloud_speed * t;
	float a = texture(cloud_noise, uv - drift).r;
	float b = texture(cloud_noise, uv * 2.3 - drift * 1.7 + vec2(0.37, 0.11)).r;
	// A stroke: noise stretched along the wind, so edges drag like a loaded brush.
	vec2 local = vec2(dot(uv - drift, wind), dot(uv - drift, vec2(-wind.y, wind.x)));
	float stroke = texture(cloud_noise, local * vec2(1.6, 7.0) + vec2(b, a) * 0.35).r;
	float n = a * 0.68 + b * 0.32 + (stroke - 0.5) * 0.3 * brush_strength;
	float edge = 1.0 - cloud_coverage;
	return smoothstep(edge - cloud_softness, edge + cloud_softness, n);
}

// One painted star per cell of the sky dome, a few of them brighter and twinkling.
vec3 stars(vec3 dir, float t) {
	vec2 cell = dir.xz / (dir.y + 0.35) * 90.0;
	vec2 id = floor(cell);
	float pick = fract(sin(dot(id, vec2(127.1, 311.7))) * 43758.5453);
	if (pick > star_density) {
		return vec3(0.0);
	}
	vec2 centre = vec2(fract(pick * 317.0), fract(pick * 911.0)) * 0.6 + 0.2;
	float d = length(fract(cell) - centre);
	float twinkle = 0.75 + 0.25 * sin(t * 2.0 + pick * 900.0);
	float glow = smoothstep(0.14, 0.0, d) * twinkle;
	return mix(vec3(0.75, 0.82, 1.0), vec3(1.0, 0.93, 0.75), fract(pick * 53.0)) * glow;
}

// The heaps on the horizon. rgb = their colour, a = how much they cover. Sampled on a circle,
// so the bank closes on itself with no seam.
vec4 heaps(vec3 dir, vec3 sun_dir, float t) {
	vec2 round_about = normalize(dir.xz + vec2(1e-5));
	vec2 drift = vec2(t * cloud_speed * 0.15);
	// Where a tower stands and how high it climbs.
	float tower = textureLod(cloud_noise, round_about * 0.27 + drift, 0.0).r;
	// Broad domes, never a thin column: the square root fattens the flanks of each heap.
	// A low bank, and here and there a head that towers over it as in the concepts.
	float bank = sqrt(smoothstep(0.42, 0.7, tower)) * smoothstep(0.42, 0.56, tower) * 0.22;
	float head = sqrt(smoothstep(0.46, 0.72, textureLod(cloud_noise, round_about * 0.2 + drift + 0.4, 0.0).r));
	// A head only rises out of a bank, or it stands alone as a column.
	float top = bank * (1.0 + head * 0.9) * cumulus;
	// Below a few degrees a heap would be a stray puff, cut out and pasted on.
	if (top < 0.07 || dir.y > top + 0.12) {
		return vec4(0.0);
	}
	// Round billows, two sizes, as wide as they are tall. The whole turns of the tile around
	// the circle (9, 27) close it with no seam.
	float turn = atan(dir.z, dir.x) / 6.2831853 + drift.x;
	vec2 puff_uv = vec2(turn * 9.0, dir.y * 1.43);
	float big = textureLod(cloud_noise, puff_uv, 0.0).r - 0.5;
	float small = textureLod(cloud_noise, puff_uv * 3.0 + vec2(0.31, 0.77), 0.0).r - 0.5;
	float edge = top + big * (0.15 + head * 0.08) + small * 0.07;
	// The crown is crisp where it is lit and frays on the far side, like a brush running dry.
	float fray = 0.022 + 0.05 * smoothstep(-0.05, 0.2, -small - big * 0.5);
	float body = smoothstep(fray, -fray, dir.y - edge) * smoothstep(0.07, 0.17, top) * 0.9;
	// Lit crowns over cool bellies; the billows inside catch the light on their upper side.
	float above = textureLod(cloud_noise, puff_uv + vec2(0.02, 0.05), 0.0).r - 0.5;
	float height = clamp(dir.y / max(edge, 0.02), 0.0, 1.0);
	float facing = dot(round_about, normalize(sun_dir.xz + vec2(1e-5)));
	float lit = clamp(height * 0.9 + (big - above) * 2.6 + small * 0.5 + facing * 0.12, 0.0, 1.0);
	lit = smoothstep(0.15, 0.85, lit);
	vec3 colour = mix(mix(cloud_shade_color, sky_horizon_color, 0.25), cloud_light_color, lit);
	// The rim takes the colour of the air behind it: a painted edge, not a paper cut.
	colour = mix(colour, mix(sky_horizon_color, sky_top_color, dir.y),
			smoothstep(edge - 0.05, edge, dir.y) * 0.45);
	// The foot dissolves in the haze of the horizon.
	colour = mix(sky_horizon_color, colour, smoothstep(0.0, 0.07, dir.y));
	return vec4(colour, body);
}

void sky() {
	vec3 dir = EYEDIR;
	float up = clamp(dir.y, 0.0, 1.0);
	vec3 col = mix(sky_horizon_color, sky_top_color, pow(up, horizon_curve));
	col = mix(col, ground_color, smoothstep(0.0, -0.08, dir.y));

	if (dir.y > 0.0 && night_amount > 0.0) {
		float star_time = AT_CUBEMAP_PASS ? 0.0 : TIME;
		col += stars(dir, star_time) * 1.5 * night_amount * smoothstep(0.02, 0.2, dir.y);
	}

	vec3 sun_dir = LIGHT0_DIRECTION;
	float sun_dot = max(dot(dir, sun_dir), 0.0);
	float halo = pow(sun_dot, mix(64.0, 2.0, sun_glow_size)) * sun_glow_strength;
	if (LIGHT0_ENABLED) {
		col += sun_glow_color * halo;
	}

	if (dir.y > 0.0) {
		// Flat dome: farther clouds shrink toward the horizon like a painted backdrop.
		vec2 uv = dir.xz / (dir.y + 0.25) * cloud_scale;
		// The radiance pass skips the wind, so reflections do not need a new cubemap every frame.
		float t = AT_CUBEMAP_PASS ? 0.0 : TIME;
		vec2 wind = dot(wind_field.xy, wind_field.xy) > 0.0 ? normalize(wind_field.xy) : vec2(0.95, 0.32);
		float d = cloud_density(uv, wind, t);
		// Light comes from the sun side of each cloud: sample a little toward the sun.
		float d_sun = cloud_density(uv + sun_dir.xz * 0.04, wind, t);
		float lit = clamp(0.6 + (d - d_sun) * 2.5 + halo * 0.5, 0.0, 1.0);
		// Painted tones with a soft step between them: a hard floor() drew stair edges.
		float band = lit * cloud_tones;
		lit = (floor(band) + smoothstep(0.15, 0.85, fract(band))) / cloud_tones;
		vec3 cloud = mix(cloud_shade_color, cloud_light_color, lit);
		cloud += sun_glow_color * halo * 0.35;
		float fade = smoothstep(0.0, 0.12, dir.y);
		col = mix(col, cloud, d * cloud_opacity * fade);
		float day = 1.0 - night_amount;
		if (cumulus > 0.0 && day > 0.0) {
			vec4 bank = heaps(dir, sun_dir, t);
			// An overcast sky swallows them.
			col = mix(col, bank.rgb, bank.a * day * (1.0 - smoothstep(0.6, 0.85, cloud_coverage)));
		}
	}
	if (LIGHT0_ENABLED && dir.y > -0.02) {
		float disc_size = sun_disc_size * mix(1.0, moon_size, night_amount);
		float disc = smoothstep(1.0 - disc_size, 1.0 - disc_size * 0.8, sun_dot);
		// By night the same light is the moon: a paler, sharper disc.
		vec3 disc_color = mix(sun_glow_color * 2.2, vec3(0.93, 0.95, 1.0), night_amount);
		if (moon_size > 1.0 && night_amount > 0.0) {
			// A large moon shows its seas, and wears a soft halo.
			float seas = texture(cloud_noise, dir.xy * 5.5).r;
			disc_color *= mix(1.0, 0.72 + 0.38 * smoothstep(0.3, 0.65, seas), night_amount);
			col += vec3(0.42, 0.55, 0.85) * pow(sun_dot, 120.0) * 0.28 * night_amount;
		}
		col = mix(col, disc_color, disc * (1.0 - cloud_coverage * 0.35));
		// A soft corona and a few uneven rays, so the sun reads as light and not as a coin.
		float day = 1.0 - night_amount;
		vec3 side = normalize(cross(sun_dir, vec3(0.0, 1.0, 0.001)));
		vec3 lift = cross(side, sun_dir);
		float angle = atan(dot(dir, lift), dot(dir, side));
		float rays = 0.5 + 0.5 * sin(angle * 11.0 + sin(angle * 5.0) * 2.0);
		col += sun_glow_color * (pow(sun_dot, 300.0) * 0.9 + pow(sun_dot, 28.0) * rays * 0.14) * day;
	}
	COLOR = col;
}
