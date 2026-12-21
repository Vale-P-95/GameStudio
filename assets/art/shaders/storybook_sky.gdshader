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
uniform float sun_disc_size : hint_range(0.0, 0.1) = 0.025;

uniform sampler2D cloud_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 cloud_light_color : source_color = vec3(0.98, 0.94, 0.86);
uniform vec3 cloud_shade_color : source_color = vec3(0.62, 0.66, 0.68);
// 0 = clear sky, 1 = fully overcast.
uniform float cloud_coverage : hint_range(0.0, 1.0) = 0.5;
uniform float cloud_softness : hint_range(0.01, 0.5) = 0.18;
uniform float cloud_scale = 0.12;
uniform vec2 cloud_wind = vec2(0.006, 0.002);
// How many painted tones the clouds use (3 = light, middle, shadow).
uniform float cloud_tones : hint_range(1.0, 8.0) = 3.0;
uniform float cloud_opacity : hint_range(0.0, 1.0) = 0.9;

float cloud_density(vec2 uv, float t) {
	float a = texture(cloud_noise, uv + cloud_wind * t).r;
	float b = texture(cloud_noise, uv * 2.3 - cloud_wind * 1.7 * t + vec2(0.37, 0.11)).r;
	float n = a * 0.68 + b * 0.32;
	float edge = 1.0 - cloud_coverage;
	return smoothstep(edge - cloud_softness, edge + cloud_softness, n);
}

void sky() {
	vec3 dir = EYEDIR;
	float up = clamp(dir.y, 0.0, 1.0);
	vec3 col = mix(sky_horizon_color, sky_top_color, pow(up, horizon_curve));
	col = mix(col, ground_color, smoothstep(0.0, -0.08, dir.y));

	vec3 sun_dir = LIGHT0_DIRECTION;
	float sun_dot = max(dot(dir, sun_dir), 0.0);
	float halo = pow(sun_dot, mix(64.0, 2.0, sun_glow_size)) * sun_glow_strength;
	if (LIGHT0_ENABLED) {
		col += sun_glow_color * halo;
		float disc = smoothstep(1.0 - sun_disc_size, 1.0 - sun_disc_size * 0.6, sun_dot);
		col = mix(col, sun_glow_color * 1.4, disc * (1.0 - cloud_coverage * 0.8));
	}

	if (dir.y > 0.0) {
		// Flat dome: farther clouds shrink toward the horizon like a painted backdrop.
		vec2 uv = dir.xz / (dir.y + 0.25) * cloud_scale;
		// The radiance pass skips the wind, so reflections do not need a new cubemap every frame.
		float t = AT_CUBEMAP_PASS ? 0.0 : TIME;
		float d = cloud_density(uv, t);
		// Light comes from the sun side of each cloud: sample a little toward the sun.
		float d_sun = cloud_density(uv + sun_dir.xz * 0.04, t);
		float lit = clamp(0.6 + (d - d_sun) * 2.5 + halo * 0.5, 0.0, 1.0);
		lit = floor(lit * cloud_tones + 0.5) / cloud_tones;
		vec3 cloud = mix(cloud_shade_color, cloud_light_color, lit);
		cloud += sun_glow_color * halo * 0.35;
		float fade = smoothstep(0.0, 0.12, dir.y);
		col = mix(col, cloud, d * cloud_opacity * fade);
	}
	COLOR = col;
}
