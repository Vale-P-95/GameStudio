// Painted storybook sky (design/art/stillmere-bibbia-visiva.md section 7, decision of 21/12/2026).
// Gradient from the light preset, a soft sun halo in the haze, a belt of clouds with a baked volume
// (tools/art/sky/bake_clouds.py) that the sun lights from where it stands, and a thin moving
// ceiling over it. No raymarching: a sky pixel costs a few texture reads.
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
// Where in the noise a land reads its clouds: two lands never stand under the same sky.
uniform vec2 cloud_place = vec2(0.0);
// The belt of clouds, half a turn wide and 45 degrees high: how much light a cloud takes from its
// right, from its left and from the side of who looks (R, G, B) and how much it covers (A).
uniform sampler2D cloud_belt : filter_linear_mipmap, repeat_enable, hint_default_transparent;
// Its turn around the land (degrees), so a land can stand its great cloud behind a landmark.
uniform float belt_turn = 0.0;
// The painted colours are for paper: in the light of the day a cloud is brighter than that.
uniform float belt_gain : hint_range(0.5, 2.0) = 1.2;
uniform float belt_opacity : hint_range(0.0, 1.0) = 1.0;
// A second, smaller and slower row of the same clouds low on the horizon (0 none).
uniform float belt_far : hint_range(0.0, 1.0) = 0.8;
// How soft the belt is (levels of detail lost): 0 painted edges, 2 a veil of mist.
uniform float belt_soft : hint_range(0.0, 4.0) = 0.0;
// Turns of the belt in a second: one an hour, when TIME starts again, so it never jumps.
uniform float belt_speed = 0.00027778;
// How low on the sky the thin ceiling comes down (dir.y): under it only the belt is seen.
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

const float BELT_TOP = 0.7853982; // 45 degrees

// One row of the belt over nothing: rgb already weighed by the cover in alpha. `size` shrinks it,
// `flip` -1 mirrors it (and the two sides of its light).
vec4 belt_row(vec3 dir, float climb, vec3 sun_dir, float t, float turn, float size, float flip,
		float haze) {
	float up = climb / (BELT_TOP * size);
	if (up >= 1.0) {
		return vec4(0.0);
	}
	float around = atan(dir.z, dir.x) / PI;
	vec2 uv = vec2(flip * (around / size - turn - t * belt_speed), 1.0 - up);
	// The edges breathe and curl slowly.
	vec2 curl = textureLod(cloud_noise, uv * vec2(9.0, 2.2) + vec2(t * 0.0021, t * 0.0013), 0.0).rg;
	uv += (curl.r - 0.5) * vec2(0.0016, 0.0060);
	// The bearing jumps at the west: the level of detail comes from the angle of a pixel.
	float pixel = length(fwidth(dir)) * 0.7;
	float lod = max(log2(pixel * float(textureSize(cloud_belt, 0).x) / (PI * size)), 0.0) + belt_soft;
	vec4 seen = textureLod(cloud_belt, uv, lod);
	float cover = seen.a * smoothstep(1.0, 0.86, up) * smoothstep(0.004, 0.05, climb);
	if (cover <= 0.003) {
		return vec4(0.0);
	}
	vec2 ahead = normalize(dir.xz + vec2(1e-5));
	float across = dot(vec2(-ahead.y, ahead.x), sun_dir.xz) * flip;
	float front = -dot(ahead, sun_dir.xz);
	float high = max(sun_dir.y, 0.0) * 0.55 + 0.08;
	float behind = max(-front, 0.0);
	vec3 share = vec3(max(across, 0.0), max(-across, 0.0), max(front, 0.0));
	float both = (seen.r + seen.g) * 0.5;
	float lit = (dot(seen.rgb, share) + both * (high + behind * 0.45))
			/ (share.r + share.g + share.b + high + behind * 0.8);
	// Three painted planes with soft passages: belly, turn of the form, crown.
	lit = smoothstep(0.08, 0.30, lit) * 0.42 + smoothstep(0.30, 0.56, lit) * 0.58;
	// With the sun behind it a cloud is dark in the body and burns at the rim.
	float glow = max(dot(dir, sun_dir), 0.0);
	float rim = (1.0 - smoothstep(0.35, 0.98, seen.a)) * behind;
	vec3 colour = mix(cloud_shade_color, cloud_light_color, clamp(lit + rim * 0.7, 0.0, 1.0));
	colour *= belt_gain;
	colour += sun_glow_color * (pow(glow, 12.0) * (0.10 + 0.7 * rim));
	// The air lies thicker in front of what stands low.
	colour = mix(colour, sky_horizon_color, clamp(haze + 0.55 * exp(-climb * 11.0), 0.0, 1.0));
	return vec4(colour * cover, cover);
}

vec4 belt(vec3 dir, vec3 sun_dir, float t) {
	float climb = asin(clamp(dir.y, 0.0, 1.0));
	vec4 near = belt_row(dir, climb, sun_dir, t, belt_turn / 180.0, 1.0, 1.0, 0.0);
	if (belt_far <= 0.0 || near.a > 0.99) {
		return near;
	}
	// It stands still, as what is far does. A third as large: the half turn is cut in three, so the row still closes on itself.
	vec4 far = belt_row(dir, climb, sun_dir, 0.0, belt_turn / 60.0 + 0.41, 1.0 / 3.0, -1.0, 0.30);
	return near + far * belt_far * (1.0 - near.a);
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
	vec3 air = mix(sky_horizon_color, sky_top_color, 0.88 * pow(clamp(dir.y, 0.0, 1.0), horizon_curve)) + sun_glow_color * pow(glow, 10.0) * sun_glow_strength * 0.35;
	// The mist is the land's own: rank after rank it gives way to the sky, and by night it thins.
	float own = range_haze * (1.0 - 0.7 * paint.a) * (1.0 - night_amount);
	colour = mix(colour, mix(air, haze_color, own), thick);
	colour = mix(colour, mix(sky_horizon_color, haze_color, own), foot);
	// Under the horizon it sinks in the haze of the ground.
	float cover = seen.a * smoothstep(RANGE_LOW, RANGE_LOW + 0.4, climb);
	return vec4(colour * cover, cover);
}

void sky() {
	vec3 dir = EYEDIR;
	float up = clamp(dir.y, 0.0, 1.0);
	vec3 col = mix(sky_horizon_color, sky_top_color, pow(up, horizon_curve));
	col = mix(col, ground_color, smoothstep(0.0, -ground_drop, dir.y));

	if (dir.y > 0.0 && night_amount > 0.0) {
		float star_time = AT_CUBEMAP_PASS ? 0.0 : TIME;
		col += stars(dir, star_time) * 1.5 * night_amount * smoothstep(0.02, 0.2, dir.y);
	}

	float veil = 0.0;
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
		// Overcast it closes down to the horizon, otherwise it leaves the low sky to the belt.
		float closed = smoothstep(0.62, 0.85, cloud_coverage);
		float fade = mix(smoothstep(ceiling_from, ceiling_from + 0.35, dir.y), smoothstep(0.0, 0.12, dir.y), closed);
		// Over the belt it is a veil, not a second set of clouds.
		col = mix(col, cloud, d * cloud_opacity * fade * mix(0.5, 1.0, closed));
		vec4 bank = belt(dir, sun_dir, t) * belt_opacity * (1.0 - closed);
		col = col * (1.0 - bank.a) + bank.rgb;
		veil = bank.a;
	}
	if (range_on) {
		vec4 land = far_range(dir, sun_dir, smoothstep(0.62, 0.85, cloud_coverage));
		col = col * (1.0 - land.a) + land.rgb;
		veil = max(veil, land.a * 1.18);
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
		col = mix(col, disc_color, disc * (1.0 - cloud_coverage * 0.35) * (1.0 - veil * 0.85));
		// A soft corona and a few uneven rays, so the sun reads as light and not as a coin.
		float day = 1.0 - night_amount;
		vec3 side = normalize(cross(sun_dir, vec3(0.0, 1.0, 0.001)));
		vec3 lift = cross(side, sun_dir);
		float angle = atan(dot(dir, lift), dot(dir, side));
		float rays = 0.5 + 0.5 * sin(angle * 11.0 + sin(angle * 5.0) * 2.0);
		col += sun_glow_color * (pow(sun_dot, 300.0) * 0.9 + pow(sun_dot, 28.0) * rays * 0.14) * day * (1.0 - veil * 0.7);
	}
	COLOR = col;
}
