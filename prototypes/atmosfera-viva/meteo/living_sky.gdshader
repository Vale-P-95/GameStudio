// PROTOTYPE - NOT FOR PRODUCTION
// Painted storybook sky whose cumulus are read from the weather map (adapted from
// assets/art/shaders/storybook_sky.gdshader). Each cloud stands over its own ground point:
// a height field on a flat base, three painted tones, no volumetric lighting.
shader_type sky;
render_mode use_debanding, use_half_res_pass;

#include "weather_common.gdshaderinc"

uniform vec3 sky_top_color : source_color = vec3(0.4, 0.6, 0.78);
uniform vec3 sky_horizon_color : source_color = vec3(0.93, 0.87, 0.73);
uniform vec3 ground_color : source_color = vec3(0.45, 0.48, 0.4);
uniform vec3 overcast_top_color : source_color = vec3(0.34, 0.41, 0.52);
uniform vec3 overcast_horizon_color : source_color = vec3(0.62, 0.66, 0.68);
uniform vec3 sun_glow_color : source_color = vec3(1.0, 0.82, 0.58);
uniform vec3 cloud_light_color : source_color = vec3(1.0, 0.94, 0.82);
uniform vec3 cloud_middle_color : source_color = vec3(0.76, 0.76, 0.82);
uniform vec3 cloud_shade_color : source_color = vec3(0.52, 0.57, 0.68);
uniform vec3 storm_shade_color : source_color = vec3(0.23, 0.27, 0.37);
uniform float cloud_far = 7000.0;

const int STEPS = 48;

// Round billows in three dimensions, seamless (one tile every eighth of the map).
global uniform sampler3D weather_puffs : filter_linear, repeat_enable;

// How far a point of the air is inside the cloud (positive) or outside (negative). The baked
// thickness says where and how high; 3D billows round the flanks and the crown like painted
// cumulus, over a flat base.
float inside(vec3 p) {
	float thick = cloud_thickness(p.xz);
	if (thick <= 0.0) {
		return -0.5;
	}
	float climb = (p.y - weather_map.z) / weather_map.w;
	vec3 air = vec3(p.x - weather_wind.z, p.y * 1.25, p.z - weather_wind.w) / weather_map.x * 6.0;
	float puff = textureLod(weather_puffs, air, 0.0).r - 0.55;
	float crumb = textureLod(weather_puffs, air * 3.0 + vec3(0.37, 0.11, 0.71), 0.0).r - 0.55;
	float top = sqrt(thick) * 0.85;
	float bulge = (puff * 0.95 + crumb * 0.13) * smoothstep(-0.02, 0.2, climb);
	return min(top - max(climb, 0.0) + bulge, thick * 6.0) - 0.05;
}

// rgb premultiplied, a cover.
vec4 painted_clouds(vec3 eye, vec3 dir) {
	if (dir.y < 0.012) {
		return vec4(0.0);
	}
	float base = weather_map.z;
	float depth = weather_map.w;
	float t0 = max(base - eye.y, 0.0) / dir.y;
	if (t0 > cloud_far) {
		return vec4(0.0);
	}
	float t1 = min(max(base + depth - eye.y, 0.0) / dir.y, t0 + 2200.0);
	float previous = t0;
	for (int i = 0; i < STEPS; i++) {
		// Finer steps near the base, where the cloud is met first.
		float f = (float(i) + 0.5) / float(STEPS);
		float t = mix(t0, t1, f * (0.45 + 0.55 * f));
		vec3 p = eye + dir * t;
		if (inside(p) <= 0.0) {
			previous = t;
			continue;
		}
		// Halvings toward the true rim: crisp painted edges with few steps.
		float lo = previous;
		float hi = t;
		for (int k = 0; k < 4; k++) {
			float mid = 0.5 * (lo + hi);
			if (inside(eye + dir * mid) > 0.0) {
				hi = mid;
			} else {
				lo = mid;
			}
		}
		p = eye + dir * hi;
		float climb = clamp((p.y - base) / depth, 0.0, 1.0);
		float thick = cloud_thickness(p.xz);
		vec3 sun = weather_sun.xyz;
		// Each billow is lit on the side where the cloud ends toward the sun.
		float toward_sun = inside(p + sun * 55.0);
		float above = inside(p + vec3(0.0, 70.0, 0.0));
		float lit = 0.46 - toward_sun * 1.7 - above * 0.7 + climb * 0.35;
		// Thin rims let the light through.
		lit += smoothstep(0.22, 0.0, thick) * 0.35;
		vec4 w = weather_at(p.xz);
		float wet = max(smoothstep(0.05, 0.5, w.g), w.b);
		float brush = textureLod(weather_noise, (p.xz - weather_wind.zw) / weather_map.x * 11.0
				+ vec2(p.y * 0.002), 0.0).b - 0.5;
		lit = clamp(lit + brush * 0.1, 0.0, 1.0);
		vec3 shade = mix(cloud_shade_color, storm_shade_color, wet);
		vec3 middle = mix(cloud_middle_color, storm_shade_color * 1.5, wet);
		vec3 light = mix(cloud_light_color, middle * 1.35, wet * 0.6);
		vec3 colour = mix(shade, middle, smoothstep(0.3, 0.46, lit));
		colour = mix(colour, light, smoothstep(0.6, 0.74, lit));
		float glow = pow(max(dot(dir, sun), 0.0), 12.0);
		colour += sun_glow_color * glow * smoothstep(0.35, 0.0, thick) * 0.6;
		if (weather_flash.z > 0.0) {
			float d = distance(p.xz, weather_flash.xy);
			colour += vec3(0.75, 0.8, 1.0) * weather_flash.z * exp(-d / 260.0) * 2.2;
		}
		// Far clouds sink into the haze.
		float haze = smoothstep(1500.0, cloud_far, hi);
		colour = mix(colour, sky_horizon_color, haze * 0.75);
		float cover = smoothstep(0.0, 0.14, thick) * (1.0 - smoothstep(cloud_far * 0.6, cloud_far, hi));
		cover *= smoothstep(0.012, 0.05, dir.y);
		return vec4(colour * cover, cover);
	}
	return vec4(0.0);
}

void sky() {
	vec3 dir = EYEDIR;
	if (AT_HALF_RES_PASS) {
		vec4 clouds = painted_clouds(POSITION, dir);
		COLOR = clouds.rgb;
		ALPHA = clouds.a;
	} else {
		float grey = smoothstep(0.1, 0.8, weather_sun.w);
		vec3 top = mix(sky_top_color, overcast_top_color, grey);
		vec3 horizon = mix(sky_horizon_color, overcast_horizon_color, grey);
		float up = clamp(dir.y, 0.0, 1.0);
		vec3 col = mix(horizon, top, pow(up, 0.6));
		col = mix(col, ground_color, smoothstep(0.0, -0.08, dir.y));
		vec3 sun = weather_sun.xyz;
		float sun_dot = max(dot(dir, sun), 0.0);
		col += sun_glow_color * (pow(sun_dot, 8.0) * 0.45 + pow(sun_dot, 300.0) * 0.8)
				* (1.0 - grey * 0.6);
		col = mix(col, sun_glow_color * 2.2, smoothstep(0.9993, 0.9996, sun_dot));
		vec4 clouds = HALF_RES_COLOR;
		col = col * (1.0 - clamp(clouds.a, 0.0, 1.0)) + clouds.rgb;
		COLOR = col;
	}
}
