// Painted storybook sky (design/art/stillmere-bibbia-visiva.md section 7, decision of 21/12/2026).
// Gradient from the light preset, a soft sun halo in the haze, clouds with a baked volume
// (tools/art/sky/bake_clouds.py) that cross it one by one, lit from where the sun stands, and a thin
// moving ceiling over them. No raymarching: a sky pixel costs a few texture reads.
shader_type sky;
render_mode use_debanding;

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
// Radius of the sun and of the moon as one minus its cosine: 0.00044 is 1.7 degrees, three times
// the true ones, as in the painted boards.
uniform float sun_disc_size : hint_range(0.0, 0.1) = 0.00044;
uniform float moon_disc_size : hint_range(0.0, 0.1) = 0.0008;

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
// Where in the noise a land reads its clouds: two lands never stand under the same sky.
uniform vec2 cloud_place = vec2(0.0);
// The clouds that cross the sky, nearest first (cloud_drift.gd moves them). `cloud_sheet`: how much
// light a cloud takes from its right, from its left and from the side of who looks (R, G, B) and
// how much it covers (A).
uniform sampler2D cloud_sheet : filter_linear_mipmap, hint_default_transparent;
// Which way it stands (x, z), and there half its width, its foot over the horizon, its own number
// and its height, all as shares of the distance.
uniform vec2 cloud_way[32];
uniform vec4 cloud_at[32];
// Its place on the sheet: corner and size, the width negative when it is mirrored.
uniform vec4 cloud_look[32];
// How worn it is (0 whole, 1 gone), the air in front of it.
uniform vec2 cloud_state[32];
uniform int cloud_count = 0;
uniform float cloud_gain : hint_range(0.3, 2.0) = 1.0;
uniform float cloud_body : hint_range(0.0, 1.0) = 1.0;
// How soft the clouds are (levels of detail lost): 0 crisp edges, 2 banks of mist.
uniform float cloud_soft : hint_range(0.0, 4.0) = 0.0;
// How low on the sky the thin ceiling comes down (dir.y): under it only the clouds are seen.
uniform float ceiling_from : hint_range(0.0, 1.0) = 0.3;
// The far scenery of the land, a full turn from north clockwise baked by tools/art/sky/bake_range.py:
// the light it takes from right, left and viewer (RGB) and its cover (A); its own colour (RGB) and
// how far it stands (A, square root of 30 km). It lies behind every mesh.
uniform sampler2D range_light : filter_linear_mipmap, repeat_enable, hint_default_transparent;
uniform sampler2D range_paint : source_color, filter_linear_mipmap, repeat_enable;
uniform bool range_on = false;
// Degrees over the horizon where the picture ends: high for a land among peaks.
uniform float range_high = 21.0;
// Share of the air of the horizon taken every 10 km.
uniform float range_air : hint_range(0.0, 20.0) = 2.6;
// Mist that lies at the foot of the scenery: how much, and how high (degrees).
uniform float range_mist : hint_range(0.0, 1.0) = 0.6;
uniform float range_mist_top : hint_range(0.1, 20.0) = 2.5;
uniform float range_gain : hint_range(0.0, 3.0) = 1.0;
// In a land closed by thick mist the far things fade into that mist, not into the sky.
uniform float range_haze : hint_range(0.0, 1.0) = 0.0;
uniform vec3 haze_color : source_color = vec3(0.4, 0.5, 0.55);
// Ice clouds read from real skies (tools/art/sky/bake_cirrus.py), for the lands that ask for them:
// how much ice covers, on a sheet that closes on itself, its fibres along the wind.
uniform sampler2D cirrus_sheet : filter_linear_mipmap, repeat_enable, hint_default_black;
// How much they cover at the thickest. At 0 the threads of noise stay.
uniform float cirrus_ice : hint_range(0.0, 1.0) = 0.0;
// 0 = day, 1 = deep night: stars and a moon disc instead of the sun.
uniform float night_amount : hint_range(0.0, 1.0) = 0.0;
// How much wider the disc of a land with a great moon covers (area, 1 = the common moon).
uniform float moon_size : hint_range(1.0, 16.0) = 1.0;
uniform float star_density : hint_range(0.0, 0.1) = 0.032;
// A land that asks for it gets, under an overcast sky, low layers with dark bellies and no sun
// through them, in place of the even ceiling.
uniform float stratus : hint_range(0.0, 1.0) = 0.0;
// The mist a land stands in, seen against the sky: thick on the horizon, thin overhead.
uniform float mist_veil : hint_range(0.0, 1.0) = 0.0;
uniform vec3 mist_color : source_color = vec3(0.7, 0.72, 0.73);
// With the sun low only the sky about it burns: `sky_horizon_color` stands there, this one on the
// far side. At 0 the horizon has one colour all around.
uniform float far_side : hint_range(0.0, 1.0) = 0.0;
uniform vec3 far_side_color : source_color = vec3(0.66, 0.74, 0.79);

// The horizon in the direction of `dir`.
vec3 horizon_at(vec3 dir, vec3 sun_dir) {
	if (far_side <= 0.0) {
		return sky_horizon_color;
	}
	float toward = dot(normalize(dir.xz + vec2(1e-5)), normalize(sun_dir.xz + vec2(1e-5)));
	float warm = smoothstep(-0.25, 1.0, toward);
	return mix(sky_horizon_color, far_side_color, far_side * (1.0 - warm * warm));
}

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

// Thin ice clouds: fibres drawn out along the wind, in patches, with no edge.
float cirrus(vec2 uv, vec2 wind, float t) {
	uv += cloud_place - wind * cloud_speed * t;
	float patch_of = texture(cloud_noise, uv * 1.3).r;
	vec2 along = vec2(dot(uv, wind), dot(uv, vec2(-wind.y, wind.x)));
	along.y += (patch_of - 0.5) * 0.07;
	float broad = texture(cloud_noise, along * vec2(1.1, 4.6) + vec2(0.21, 0.63)).r;
	float fine = texture(cloud_noise, along * vec2(3.0, 19.0) + vec2(broad * 0.12, 0.0)).r;
	float body = smoothstep(0.62 - cloud_coverage * 0.5, 1.02 - cloud_coverage * 0.35, patch_of * 0.6 + broad * 0.4);
	return body * (0.35 + 0.65 * smoothstep(0.25, 0.75, fine * 0.65 + broad * 0.35));
}

const float CIRRUS_SPAN = 3.4; // of the flat dome, the same number as in bake_cirrus.py

// Real ice clouds on the flat dome (`flat_dome`). They drift by whole sheets in an hour, when TIME starts
// again, so nothing jumps; another slow noise thickens and clears them: the sheet never comes back alike.
float real_cirrus(vec2 flat_dome, vec2 wind, float t) {
	vec2 along = vec2(dot(flat_dome, wind), dot(flat_dome, vec2(-wind.y, wind.x))) / CIRRUS_SPAN + cloud_place;
	float hour = t / 3600.0;
	float ice = texture(cirrus_sheet, along - vec2(4.0 * hour, 0.0)).r;
	float thick = texture(cloud_noise, along * vec2(0.5, 1.0) + vec2(-5.0 * hour, 2.0 * hour)).r;
	return ice * smoothstep(0.66 - cloud_coverage, 1.0 - cloud_coverage, thick);
}

// How thick the low clouds are over one point of their base: heaps joined in banks, their edges torn.
// `coarse` 1 leaves the rags out, for the samples that only look for light.
float heaps(vec2 at, vec2 wind, float t, float coarse) {
	at -= wind * cloud_speed * t * 6.0;
	vec4 broad = texture(cloud_noise, at * 0.075 + cloud_place);
	float bank = texture(cloud_noise, at * 0.03 + 0.61).r;
	float heap = texture(cloud_noise, at * 0.21 + vec2(broad.r, bank) * 0.22).r;
	float body = bank * 0.42 + broad.r * 0.36 + heap * 0.22;
	if (coarse < 1.0) {
		// Round heads: noise folded on itself.
		float fold = abs(texture(cloud_noise, at * 0.37 + heap * 0.18).r * 2.0 - 1.0);
		body += (0.32 - fold) * 0.11;
	}
	return smoothstep(0.38, 0.6, body);
}

// The overcast sky in one direction: a pale ceiling, and under it low banks with a body: bright
// where they face the light above, dark under the belly.
vec3 lowering(vec3 dir, vec3 sun_dir, vec2 wind, float t) {
	// A curved ceiling: near the horizon the clouds crowd without being drawn into lines.
	float high = max(dir.y, 0.0);
	vec2 at = dir.xz * (2.0 / (high + sqrt(high * high + 0.2)));
	float thick = heaps(at, wind, t, 0.0);
	// Farther along the ground is lower in the picture: thicker behind than before, it is the crown.
	float beyond = heaps(at * 1.10, wind, t, 1.0);
	float before = heaps(at * 0.90, wind, t, 1.0);
	float lit = clamp(0.5 + (beyond - before) * 1.5, 0.0, 1.0);
	vec3 pale = mix(cloud_light_color, sky_horizon_color, 0.3);
	vec3 belly = cloud_shade_color * 0.72;
	vec3 body = mix(belly, cloud_light_color, smoothstep(0.1, 1.0, lit) * mix(1.0, 0.55, thick));
	vec3 colour = mix(pale, body, thick * 0.9);
	// The sun is only a broad paler place, never a disc.
	colour *= 1.0 + 0.14 * pow(max(dot(dir, sun_dir), 0.0), 5.0);
	return mix(colour, sky_horizon_color, exp(-high * 9.0) * 0.8);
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

// All the clouds in one direction over nothing: rgb already weighed by the cover in alpha.
vec4 drifting(vec3 dir, vec3 sun_dir, float t) {
	float climb = asin(clamp(dir.y, -1.0, 1.0));
	// The bearing jumps at the west: the level of detail comes from the angle of a pixel.
	float pixel = length(fwidth(dir)) * 0.7;
	vec2 sheet = vec2(textureSize(cloud_sheet, 0));
	vec2 ahead = normalize(dir.xz + vec2(1e-5));
	float across = dot(vec2(-ahead.y, ahead.x), sun_dir.xz);
	float front = -dot(ahead, sun_dir.xz);
	float behind = max(-front, 0.0);
	float high = max(sun_dir.y, 0.0) * 0.7 + 0.10;
	vec3 share = vec3(max(across, 0.0), max(-across, 0.0), max(front, 0.0));
	float all = share.r + share.g + share.b + high + behind * 0.8;
	float glow = max(dot(dir, sun_dir), 0.0);
	float near_sun = pow(glow, 12.0);
	// The shade of a cloud holds the blue of the sky over it, its light the colour of the sun.
	vec3 shade = mix(cloud_shade_color, sky_top_color, 0.22);
	vec3 half_light = mix(cloud_shade_color, cloud_light_color, 0.62);
	vec3 low_sky = horizon_at(dir, sun_dir);
	vec4 sum = vec4(0.0);
	for (int i = 0; i < cloud_count; i++) {
		vec4 at = cloud_at[i];
		// Each stands upright on a plane that faces the land: its foot is straight, not an arc.
		vec2 way = cloud_way[i];
		float ahead_of = dot(dir.xz, way);
		if (ahead_of <= 0.05) {
			continue;
		}
		float x = dot(dir.xz, vec2(-way.y, way.x)) / (ahead_of * at.x);
		float y = (dir.y / ahead_of - at.y) / at.w;
		if (abs(x) >= 1.0 || y <= 0.0 || y >= 1.0) {
			continue;
		}
		vec4 look = cloud_look[i];
		vec2 state = cloud_state[i];
		vec2 inside = vec2(x * 0.5 + 0.5, 1.0 - y);
		// Its own noise travels with it and turns over slowly: the heads boil, the edges fray.
		vec2 grain = vec2(x * at.x, y * at.w) / at.w * 0.55 + at.z * vec2(7.3, 3.9);
		vec4 boil = textureLod(cloud_noise, grain + vec2(t * 0.0009, -t * 0.0016), 0.0);
		float curl = textureLod(cloud_noise, grain * 3.1 + vec2(-t * 0.0021, t * 0.0013), 0.0).r;
		vec2 bend = vec2(boil.r - 0.5, curl - 0.5) * vec2(0.055, 0.10) * smoothstep(0.0, 0.25, y);
		inside = clamp(inside + bend * vec2(at.w / at.x, 1.0), 0.001, 0.999);
		float lod = max(log2(pixel * abs(look.w) * sheet.y / at.w), 0.0) + cloud_soft;
		// As it goes it loses its details first, then its body: a breath, not crumbs.
		lod = max(lod, state.x * 4.0);
		vec4 seen = textureLod(cloud_sheet, look.xy + inside * look.zw, lod);
		// It wears away from the thin parts inwards, where the noise lets it.
		float bite = state.x * (0.25 + 0.8 * boil.r + 0.25 * curl) + 0.10 * (boil.r - 0.4);
		float cover = clamp((seen.a - max(bite, 0.0)) / max(1.0 - bite, 0.45), 0.0, 1.0);
		cover *= smoothstep(0.0, 0.03, climb) * (1.0 - state.x * state.x);
		if (cover <= 0.004) {
			continue;
		}
		vec3 faces = look.z < 0.0 ? seen.grb : seen.rgb;
		float lit = (dot(faces, share) + (faces.r + faces.g) * 0.5 * (high + behind * 0.45)) / all;
		// From the belly to the crown without steps; only the last light keeps an edge.
		lit *= mix(0.72, 1.0, smoothstep(0.0, 0.45, y));
		vec3 colour = mix(shade, half_light, smoothstep(0.03, 0.42, lit));
		colour = mix(colour, cloud_light_color, smoothstep(0.34, 0.78, lit));
		// With the sun behind it a cloud is dark in the body and burns at the rim.
		float rim = (1.0 - smoothstep(0.25, 0.95, cover)) * behind;
		colour = mix(colour, cloud_light_color, rim * 0.6) * cloud_gain;
		colour += sun_glow_color * near_sun * (0.10 + 0.7 * rim);
		// The air lies thicker in front of what stands low and far.
		colour = mix(colour, low_sky, clamp(state.y + 0.45 * exp(-climb * 11.0), 0.0, 1.0));
		sum += vec4(colour, 1.0) * (cover * (1.0 - sum.a));
		if (sum.a > 0.985) {
			break;
		}
	}
	return sum;
}

const float RANGE_LOW = -1.5; // degrees, the same number as in bake_range.py

// Mountains, cliffs and woods kilometres away over nothing: rgb already weighed by the cover.
// `closed`: 1 under an overcast sky, when the air is twice as thick.
vec4 far_range(vec3 dir, vec3 sun_dir, float closed) {
	float climb = degrees(asin(clamp(dir.y, -1.0, 1.0)));
	float up = (climb - RANGE_LOW) / (range_high - RANGE_LOW);
	if (up <= 0.0 || up >= 1.0) {
		return vec4(0.0);
	}
	vec2 uv = vec2(atan(dir.x, -dir.z) / TAU, 1.0 - up);
	float pixel = length(fwidth(dir)) * 0.7;
	float lod = max(log2(pixel * float(textureSize(range_light, 0).x) / TAU), 0.0);
	// The picture closes on itself around, not up and down.
	float edge = exp2(lod) / float(textureSize(range_light, 0).y);
	uv.y = clamp(uv.y, edge, 1.0 - edge);
	vec4 seen = textureLod(range_light, uv, lod);
	if (seen.a <= 0.003) {
		return vec4(0.0);
	}
	vec4 paint = textureLod(range_paint, uv, max(lod - 1.0, 0.0));
	vec2 ahead = normalize(dir.xz + vec2(1e-5));
	float across = dot(vec2(-ahead.y, ahead.x), sun_dir.xz);
	float front = -dot(ahead, sun_dir.xz);
	vec3 share = vec3(max(across, 0.0), max(-across, 0.0), max(front, 0.0));
	float high = max(sun_dir.y, 0.0) * 0.5 + 0.06;
	float behind = max(-front, 0.0);
	float lit = (dot(seen.rgb, share) + (seen.r + seen.g) * 0.5 * high)
			/ (share.r + share.g + share.b + high + behind * 1.4);
	lit = smoothstep(0.05, 0.62, lit);
	// The light of the clouds paints what it touches, the sky fills the shade.
	vec3 fill = mix(cloud_shade_color, sky_top_color, 0.5) * 0.62;
	vec3 colour = paint.rgb * mix(fill, cloud_light_color * 1.25, lit) * range_gain;
	float thick = 1.0 - exp(-paint.a * paint.a * 3.0 * range_air * (1.0 + closed));
	float foot = range_mist * (1.0 - smoothstep(0.0, range_mist_top, climb)) * smoothstep(0.05, 0.4, paint.a);
	float glow = max(dot(dir, sun_dir), 0.0);
	// Far things take the colour of the sky they stand against, a little paler.
	vec3 low_sky = horizon_at(dir, sun_dir);
	vec3 air = mix(low_sky, sky_top_color, 0.88 * pow(clamp(dir.y, 0.0, 1.0), horizon_curve)) + sun_glow_color * pow(glow, 10.0) * sun_glow_strength * 0.35;
	// The mist is the land's own: rank after rank it gives way to the sky, and by night it thins.
	float own = range_haze * (1.0 - 0.7 * paint.a) * (1.0 - night_amount);
	colour = mix(colour, mix(air, haze_color, own), thick);
	colour = mix(colour, mix(low_sky, haze_color, own), foot);
	// Under the horizon it sinks in the haze of the ground.
	float cover = seen.a * smoothstep(RANGE_LOW, RANGE_LOW + 0.4, climb);
	return vec4(colour * cover, cover);
}

// How far `dir` is from the light (radians), measured on the screen: `dx` and `dy` are the steps of
// `dir` from one pixel to the next. A wide lens draws a round thing as an egg near the edges of the
// picture; measured this way sun and moon stay round everywhere. Good within some ten degrees.
float round_distance(vec3 dir, vec3 to_light, vec3 dx, vec3 dy) {
	vec3 away = to_light - dir;
	float xx = dot(dx, dx);
	float xy = dot(dx, dy);
	float yy = dot(dy, dy);
	float det = max(xx * yy - xy * xy, 1e-20);
	float along = dot(dx, away);
	float across = dot(dy, away);
	vec2 pixels = vec2(yy * along - xy * across, xx * across - xy * along) / det;
	float widest = 0.5 * (xx + yy) + sqrt(0.25 * (xx - yy) * (xx - yy) + xy * xy);
	return length(pixels) * sqrt(widest);
}

void sky() {
	vec3 dir = EYEDIR;
	vec3 dx = dFdx(dir);
	vec3 dy = dFdy(dir);
	float up = clamp(dir.y, 0.0, 1.0);
	vec3 col = mix(horizon_at(dir, LIGHT0_DIRECTION), sky_top_color, pow(up, horizon_curve));
	col = mix(col, ground_color, smoothstep(0.0, -ground_drop, dir.y));

	if (dir.y > 0.0 && night_amount > 0.0) {
		float star_time = AT_CUBEMAP_PASS ? 0.0 : TIME;
		col += stars(dir, star_time) * 1.5 * night_amount * smoothstep(0.02, 0.2, dir.y);
	}

	float veil = 0.0;
	// How much of sun and rays low layers and mist put out.
	float hidden = max(stratus * smoothstep(0.62, 0.85, cloud_coverage), mist_veil);
	vec3 sun_dir = LIGHT0_DIRECTION;
	float sun_dot = max(dot(dir, sun_dir), 0.0);
	float halo = pow(sun_dot, mix(64.0, 2.0, sun_glow_size)) * sun_glow_strength * (1.0 - hidden);
	if (LIGHT0_ENABLED) {
		col += sun_glow_color * halo;
	}

	if (dir.y > 0.0) {
		// Flat dome: farther clouds shrink toward the horizon like a painted backdrop.
		vec2 uv = dir.xz / (dir.y + 0.25) * cloud_scale;
		// The radiance pass skips the wind, so reflections do not need a new cubemap every frame.
		float t = AT_CUBEMAP_PASS ? 0.0 : TIME;
		vec2 wind = dot(wind_field.xy, wind_field.xy) > 0.0 ? normalize(wind_field.xy) : vec2(0.95, 0.32);
		float closed = smoothstep(0.62, 0.85, cloud_coverage);
		if (closed < 1.0) {
			// High over the clouds only threads of ice, combed by the wind.
			float thread = 0.0;
			if (cirrus_ice > 0.0) {
				thread = real_cirrus(dir.xz / (dir.y + 0.25), wind, t) * cirrus_ice / 0.62;
			} else {
				thread = cirrus(uv, wind, t);
			}
			thread *= smoothstep(ceiling_from, ceiling_from + 0.35, dir.y);
			vec3 ice = mix(cloud_light_color, sky_top_color, 0.18) + sun_glow_color * halo * 0.35;
			col = mix(col, ice, thread * cloud_opacity * 0.62 * (1.0 - closed));
		}
		if (closed > 0.0) {
			// Overcast: one ceiling down to the horizon.
			float d = cloud_density(uv, wind, t);
			// Light comes from the sun side of each cloud: sample a little toward the sun.
			float d_sun = cloud_density(uv + sun_dir.xz * 0.04, wind, t);
			float lit = clamp(0.6 + (d - d_sun) * 2.5 + halo * 0.5, 0.0, 1.0);
			// A hint of painted tones, never flat patches.
			float band = lit * cloud_tones;
			lit = mix(lit, (floor(band) + smoothstep(0.15, 0.85, fract(band))) / cloud_tones, 0.35);
			vec3 cloud = mix(cloud_shade_color, cloud_light_color, lit);
			cloud += sun_glow_color * halo * 0.35;
			col = mix(col, cloud, d * cloud_opacity * smoothstep(0.0, 0.12, dir.y) * closed);
			if (stratus > 0.0) {
				col = mix(col, lowering(dir, sun_dir, wind, t), stratus * closed);
			}
		}
		vec4 bank = drifting(dir, sun_dir, t) * cloud_body * (1.0 - closed);
		col = col * (1.0 - bank.a) + bank.rgb;
		veil = bank.a;
	}
	if (range_on) {
		vec4 land = far_range(dir, sun_dir, smoothstep(0.62, 0.85, cloud_coverage));
		col = col * (1.0 - land.a) + land.rgb;
		veil = max(veil, land.a * 1.18);
	}
	// Beyond some 37 degrees nothing of what follows is left to see.
	if (LIGHT0_ENABLED && dir.y > -0.02 && sun_dot > 0.8 && hidden < 1.0) {
		vec3 side = normalize(cross(sun_dir, vec3(0.0, 1.0, 0.001)));
		vec3 lift = cross(side, sun_dir);
		vec2 off = vec2(dot(dir, side), dot(dir, lift));
		float disc_size = mix(sun_disc_size, moon_disc_size * moon_size, night_amount);
		float round_dot = sun_dot;
		if (!AT_CUBEMAP_PASS && sun_dot > 0.97) {
			round_dot = cos(min(round_distance(dir, sun_dir, dx, dy), 1.5));
			round_dot = mix(sun_dot, round_dot, smoothstep(0.97, 0.99, sun_dot));
		}
		float disc = smoothstep(1.0 - disc_size, 1.0 - disc_size * 0.8, round_dot);
		// The disc keeps a breath of the colour of the hour, or it clips to a flat acid yellow.
		vec3 fire = mix(vec3(1.0, 0.97, 0.90), sun_glow_color / max(sun_glow_color.r, 0.01), 0.45);
		// By night the same light is the moon: a paler, sharper disc.
		vec3 disc_color = mix(fire * 1.7, vec3(0.93, 0.95, 1.0), night_amount);
		if (night_amount > 0.0 && disc > 0.0) {
			// The moon shows its seas, as large as its disc allows.
			float seas = textureLod(cloud_noise, off * 5.0 / sqrt(moon_size) + 0.37, 0.0).r;
			disc_color *= mix(1.0, 0.74 + 0.36 * smoothstep(0.3, 0.65, seas), night_amount);
		}
		if (moon_size > 1.0 && night_amount > 0.0) {
			// A large one wears a soft halo.
			col += vec3(0.42, 0.55, 0.85) * pow(sun_dot, 120.0) * 0.28 * night_amount;
		}
		col = mix(col, disc_color, disc * (1.0 - cloud_coverage * 0.35) * (1.0 - veil * 0.85) * (1.0 - hidden));
		// A soft corona and a few uneven rays, so the sun reads as light and not as a coin.
		float day = 1.0 - night_amount;
		float angle = atan(off.y, off.x);
		float rays = 0.5 + 0.5 * sin(angle * 11.0 + sin(angle * 5.0) * 2.0);
		vec3 corona = fire * pow(round_dot, 1400.0) * 0.7;
		corona += sun_glow_color * (pow(sun_dot, 180.0) * 0.22 + pow(sun_dot, 28.0) * rays * 0.14);
		col += corona * day * (1.0 - veil * 0.7) * (1.0 - hidden);
	}
	if (mist_veil > 0.0) {
		col = mix(col, mist_color, mist_veil * mix(0.72, 1.0, exp(-max(dir.y, 0.0) * 4.0)));
	}
	COLOR = col;
}
