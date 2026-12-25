// Painted storybook sky (design/art/stillmere-bibbia-visiva.md section 7, decision of 21/12/2026).
// Gradient from the light preset, a soft sun halo in the haze and two layers of slow,
// cream clouds with three painted tones. No raymarching: the clouds are two noise lookups
// projected on a flat dome, so the cost stays a few texture reads per sky pixel.
shader_type sky;
// The cumulus, the dearest part, is painted at half resolution and laid over the rest. The
// Compatibility renderer keeps no alpha in that picture, so there it is painted at full size.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
render_mode use_debanding;
#else
render_mode use_debanding, use_half_res_pass;
#define HALF_RES_HEAPS
#endif

uniform vec3 sky_top_color : source_color = vec3(0.56, 0.71, 0.8);
uniform vec3 sky_horizon_color : source_color = vec3(0.95, 0.89, 0.75);
uniform vec3 ground_color : source_color = vec3(0.55, 0.58, 0.52);
// How far under the horizon (dir.y) the sky turns into the ground. Deeper where a sea mirrors the
// sky: the waves tilt the mirror a little under the horizon, and brown ground stained the water.
uniform float ground_drop : hint_range(0.01, 1.0) = 0.08;
// Exponent of the gradient: lower keeps the pale horizon band thinner.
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
uniform float cumulus : hint_range(0.0, 1.3) = 0.8;
// Where in the noise a land reads its clouds: two lands never stand under the same sky.
uniform vec2 cloud_place = vec2(0.0);
// One towering cloud at a bearing of the land, as a concept paints it behind its landmark:
// xy the bearing on the ground (x, z), z how high it climbs (dir.y), w its half width (radians).
uniform vec4 great_cloud = vec4(0.0);
// 0 = day, 1 = deep night: stars and a moon disc instead of the sun.
uniform float night_amount : hint_range(0.0, 1.0) = 0.0;
// How much larger than the sun's disc the moon is drawn (1 = the same).
uniform float moon_size : hint_range(1.0, 8.0) = 1.0;
uniform float star_density : hint_range(0.0, 0.1) = 0.032;

// `wind` is the direction on the ground. Minus: the pattern then travels downwind.
float cloud_density(vec2 uv, vec2 wind, float t) {
	vec2 drift = wind * cloud_speed * t;
	uv += cloud_place;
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
// The billows of a cumulus, back to front: x along the bearing (in half widths), y the
// climb (in heights), z the radius (in heights).
const int GREAT_BILLOWS = 14;
const vec3 GREAT_SHAPE[GREAT_BILLOWS] = {
	vec3(1.05, 0.12, 0.17), vec3(-1.05, 0.14, 0.16), vec3(0.78, 0.22, 0.22),
	vec3(0.42, 0.62, 0.24), vec3(0.12, 0.82, 0.21), vec3(-0.08, 0.66, 0.24),
	vec3(-0.66, 0.42, 0.22), vec3(-0.80, 0.24, 0.20), vec3(0.50, 0.34, 0.28),
	vec3(0.16, 0.50, 0.29), vec3(-0.38, 0.34, 0.27), vec3(0.72, 0.16, 0.17),
	vec3(-0.08, 0.20, 0.30), vec3(0.34, 0.15, 0.24)
};

// One cumulus standing on the horizon: `off` is the angle from its centre, `wide` and `high`
// its half width (radians) and climb (dir.y), `flip` -1 mirrors its billows. Built from
// round billows instead of noise alone, so it keeps the solid, climbing shape of a painted
// cumulus; the noise only roughens their rims.
vec4 cumulus_cloud(vec3 dir, vec3 sun_dir, float t, float off, float wide, float high,
		float flip) {
	vec2 p = vec2(off / wide, dir.y / high);
	if (abs(p.x) > 1.5 || p.y > 1.2 || dir.y < -0.01) {
		return vec4(0.0);
	}
	// No billow climbs above this roof: the open sky over a heap costs nothing.
	if (p.y > 1.3 - 0.55 * abs(p.x)) {
		return vec4(0.0);
	}
	// From here both axes are in heights, so the billows stay round.
	p.x *= wide / high;
	vec2 uv = vec2(off * 1.9, dir.y * 1.9) + vec2(t * cloud_speed * 0.1);
	float rough = textureLod(cloud_noise, uv, 0.0).r - 0.5;
	float fine = textureLod(cloud_noise, uv * 3.3 + vec2(0.37, 0.11), 0.0).r - 0.5;
	vec2 q = p + vec2(rough * 0.17, fine * 0.07);
	// The bearing of the middle of the heap: one heap has one lit side. Read at the pixel, the
	// side flipped along the bearing of the sun and cut the heap in two. It turns by degrees, so
	// a heap that drifts past the sun does not flip either.
	vec2 ahead = normalize(dir.xz + vec2(1e-5));
	vec2 centre = mat2(vec2(cos(off), -sin(off)), vec2(sin(off), cos(off))) * ahead;
	float side = clamp(dot(vec2(-centre.y, centre.x), sun_dir.xz) * 4.0, -1.0, 1.0);
	vec2 light_from = normalize(vec2(side * 0.7, 0.75));
	float lit = 0.0;
	float body = 0.0;
	for (int i = 0; i < GREAT_BILLOWS; i++) {
		vec2 from = q - vec2(GREAT_SHAPE[i].x * flip * wide / high, GREAT_SHAPE[i].y);
		float r = GREAT_SHAPE[i].z;
		float away = length(from);
		float depth = r - away + rough * 0.09 + fine * 0.035;
		float cover = smoothstep(-0.012, 0.012, depth);
		if (cover <= 0.0) {
			continue;
		}
		// A lit crown on the sun's side of every billow, a cool belly under it.
		float turn = dot(from / max(r, 0.001), light_from);
		float own = smoothstep(0.12, 0.42, turn + fine * 0.35 + rough * 0.4 + (p.y - 0.55) * 0.8);
		// The rim of a billow in front melts into the one behind where both are in shade.
		float over = cover * max(smoothstep(0.0, 0.09, depth), max(own, 1.0 - body));
		lit = mix(lit, own, over);
		body = max(body, cover);
	}
	vec3 shade = mix(cloud_shade_color, sky_horizon_color, 0.15 + 0.35 * (1.0 - clamp(p.y * 2.0, 0.0, 1.0)));
	vec3 colour = mix(shade, cloud_light_color, lit);
	colour = mix(sky_horizon_color, colour, smoothstep(0.0, 0.09, dir.y));
	return vec4(colour, body * 0.96);
}

vec4 great_heap(vec3 dir, vec3 sun_dir, float t) {
	vec2 round_about = normalize(dir.xz + vec2(1e-5));
	vec2 centre = normalize(great_cloud.xy);
	// Signed angle from the centre of the cloud, positive to the right of who looks at it.
	float off = atan(centre.x * round_about.y - centre.y * round_about.x, dot(centre, round_about));
	return cumulus_cloud(dir, sun_dir, t, off, great_cloud.w, great_cloud.z, 1.0);
}

// The bank: the horizon is cut in cells, each with its own heap or none. A heap never
// reaches past the next cell, so a pixel looks at two of them.
const float HEAP_CELLS = 8.0;

vec4 heaps(vec3 dir, vec3 sun_dir, float t) {
	if (dir.y > 0.62 * cumulus || cumulus <= 0.0) {
		return vec4(0.0);
	}
	float around = atan(dir.z, dir.x) / 6.2831853 * HEAP_CELLS + t * cloud_speed * 0.4;
	float own = floor(around);
	float next = own + (fract(around) < 0.5 ? -1.0 : 1.0);
	vec4 bank = vec4(0.0);
	for (int i = 0; i < 2; i++) {
		float cell = i == 0 ? next : own;
		float id = mod(cell, HEAP_CELLS) + floor(cloud_place.x * 31.0 + cloud_place.y * 57.0);
		vec3 dice = fract(vec3(id * 0.1031, id * 0.1137, id * 0.0973));
		dice += dot(dice, dice.yzx + 33.33);
		dice = fract((dice.xxy + dice.yzz) * dice.zyx);
		// Some cells stay open sky.
		if (dice.x < 0.22) {
			continue;
		}
		// Mostly low heaps, here and there one that towers over them.
		float high = (0.15 + dice.y * dice.y * 0.25) * cumulus / 0.8;
		float wide = min(high * (1.2 + dice.z * 0.8), 0.44);
		float off = (around - cell - 0.35 - dice.z * 0.3) / HEAP_CELLS * 6.2831853;
		vec4 heap = cumulus_cloud(dir, sun_dir, t, off, wide, high, dice.x < 0.65 ? -1.0 : 1.0);
		bank = vec4(mix(bank.rgb, heap.rgb, max(heap.a, step(bank.a, 0.0))),
				max(bank.a, heap.a));
	}
	return bank;
}

// Both cumulus layers over nothing, colour already weighed by cover (so that stretching the
// half resolution picture leaves no dark rim). The great one stands behind the bank.
vec4 all_heaps(vec3 dir, vec3 sun_dir, float t) {
	vec4 sum = vec4(0.0);
	if (dir.y <= 0.0 || cumulus <= 0.0 || night_amount >= 1.0) {
		return sum;
	}
	if (great_cloud.z > 0.0) {
		vec4 great = great_heap(dir, sun_dir, t);
		sum = vec4(great.rgb * great.a, great.a);
	}
	vec4 bank = heaps(dir, sun_dir, t);
	return vec4(bank.rgb * bank.a, bank.a) + sum * (1.0 - bank.a);
}

void sky() {
	vec3 dir = EYEDIR;
	if (AT_HALF_RES_PASS) {
#ifdef HALF_RES_HEAPS
		// The radiance pass skips the wind, so reflections do not need a new cubemap every frame.
		vec4 heaped = all_heaps(dir, LIGHT0_DIRECTION, AT_CUBEMAP_PASS ? 0.0 : TIME);
		COLOR = heaped.rgb;
		ALPHA = heaped.a;
#endif
	} else {
		float up = clamp(dir.y, 0.0, 1.0);
		vec3 col = mix(sky_horizon_color, sky_top_color, pow(up, horizon_curve));
		col = mix(col, ground_color, smoothstep(0.0, -ground_drop, dir.y));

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
				// An overcast sky swallows them all.
				float clear = day * (1.0 - smoothstep(0.6, 0.85, cloud_coverage));
	#ifdef HALF_RES_HEAPS
			vec4 heaped = HALF_RES_COLOR;
#else
			vec4 heaped = all_heaps(dir, sun_dir, t);
#endif
				col = col * (1.0 - heaped.a * clear) + heaped.rgb * clear;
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
}
