// PROTOTYPE - NOT FOR PRODUCTION
// One full screen pass over the opaque picture: cloud shadows, wet ground and puddles,
// distant rain curtains and the rainbow, all from the weather map.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, fog_disabled;

#include "weather_common.gdshaderinc"

uniform sampler2D screen_texture : hint_screen_texture, filter_nearest;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 shadow_tint : source_color = vec3(0.56, 0.62, 0.79);
uniform vec3 curtain_color : source_color = vec3(0.34, 0.42, 0.58);
uniform vec3 curtain_lit_color : source_color = vec3(0.85, 0.82, 0.78);
uniform vec3 sky_top_color : source_color = vec3(0.4, 0.6, 0.78);
uniform vec3 sky_horizon_color : source_color = vec3(0.93, 0.87, 0.73);
uniform float curtain_far = 3800.0;
uniform float rainbow_strength = 1.0;
uniform bool rain_anywhere = true;

const int CURTAIN_STEPS = 16;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// One expanding drop ring per cell of a puddle.
float ring(vec2 p, float t) {
	vec2 id = floor(p);
	float beat = t * 1.4 + hash(id);
	float age = fract(beat);
	vec2 centre = vec2(hash(id + floor(beat)), hash(id.yx + floor(beat) * 1.7)) * 0.4 + 0.3;
	float d = length(fract(p) - centre);
	return smoothstep(0.045, 0.0, abs(d - age * 0.28)) * (1.0 - age);
}

void fragment() {
	vec3 col = textureLod(screen_texture, SCREEN_UV, 0.0).rgb;
	float raw = textureLod(depth_texture, SCREEN_UV, 0.0).r;
	bool is_sky = raw <= 0.000001;
	vec4 view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(raw, 0.00001), 1.0);
	view.xyz /= view.w;
	vec3 world = (INV_VIEW_MATRIX * vec4(view.xyz, 1.0)).xyz;
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 dir = normalize(world - eye);
	float dist = is_sky ? curtain_far : length(world - eye);
	vec3 sun = weather_sun.xyz;

	if (!is_sky) {
		vec3 normal = normalize(cross(dFdx(world), dFdy(world)));
		float flatness = smoothstep(0.965, 0.995, abs(normal.y));
		vec4 ground = textureLod(weather_ground, world.xz / weather_map.x, 0.0);
		float shaded = sun_blocked(world);
		float near = 1.0 - smoothstep(110.0, 280.0, dist);
		float wet = smoothstep(0.0, 0.5, ground.r);
		if (wet > 0.0) {
			// Wet paint is darker and richer.
			float grey = dot(col, vec3(0.299, 0.587, 0.114));
			col = mix(col, max(mix(vec3(grey), col, 1.3), vec3(0.0)) * 0.6, wet * 0.8);
		}
		col *= mix(vec3(1.0), shadow_tint, shaded * (1.0 - smoothstep(1800.0, 3500.0, dist)));
		// Puddles fill the low spots first and shrink back as they dry.
		float low = textureLod(weather_noise, world.xz / 110.0, 0.0).r * 0.7
				+ textureLod(weather_noise, world.xz / 31.0, 0.0).r * 0.3;
		float level = mix(0.2, 0.41, ground.g);
		float puddle = smoothstep(level + 0.012, level - 0.012, low) * flatness * near
				* smoothstep(0.02, 0.15, ground.g);
		float grazing = pow(1.0 - clamp(-dir.y, 0.0, 1.0), 3.0);
		if (wet > 0.0) {
			// A thin sheen of sky on the soaked ground.
			col = mix(col, sky_horizon_color * 0.8, wet * flatness * grazing * 0.12 * (1.0 - shaded * 0.5));
		}
		if (puddle > 0.0) {
			vec3 back = vec3(dir.x, max(-dir.y, 0.01), dir.z);
			vec3 mirror = mix(sky_horizon_color, sky_top_color, pow(clamp(back.y * 2.0, 0.0, 1.0), 0.6));
			float up = max(weather_map.z - world.y, 0.0) / max(back.y, 0.04);
			float cover = cloud_cover(world.xz + back.xz * min(up, 5000.0));
			mirror = mix(mirror, vec3(0.62, 0.64, 0.68), cover);
			mirror += rainbow_colour(back) * 0.25 * (1.0 - sun_blocked(world));
			float rain = weather_at(world.xz).g;
			if (rain > 0.03 && dist < 45.0) {
				float rings = ring(world.xz * 2.2, TIME) + ring(world.xz * 3.1 + 7.3, TIME * 1.17);
				mirror += vec3(0.55) * rings * smoothstep(0.03, 0.3, rain) * (1.0 - dist / 45.0);
			}
			col = mix(col, mirror * 0.7, puddle * (0.45 + 0.45 * grazing));
		}
		if (weather_flash.z > 0.0) {
			col *= 1.0 + weather_flash.z * 1.6 * exp(-distance(world.xz, weather_flash.xy) / 700.0);
		}
	}

	// Rain seen from afar: walk the ray below the cloud base and gather the falling water.
	float reach = min(dist, curtain_far);
	if (dir.y > 0.001) {
		reach = min(reach, max(weather_map.z + 40.0 - eye.y, 0.0) / dir.y);
	}
	float jitter = fract(52.98 * fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00583))));
	float depth_sum = 0.0;
	float lit_sum = 0.0;
	float bow_sum = 0.0;
	float previous = 0.0;
	// Hanging strands: noise that changes along the bearing and barely with the height.
	float bearing = atan(dir.z, dir.x);
	for (int i = 0; i < CURTAIN_STEPS && rain_anywhere; i++) {
		float f = (float(i) + 0.5 + (jitter - 0.5) * 0.35) / float(CURTAIN_STEPS);
		float t = reach * f * (0.35 + 0.65 * f);
		float seg = t - previous;
		previous = t;
		vec3 p = eye + dir * t;
		// Drops drift downwind while they fall from the base.
		vec2 from = p.xz - weather_wind.xy * max(weather_map.z - p.y, 0.0) / 34.0;
		float rain = weather_at(from).g;
		if (rain < 0.08) {
			continue;
		}
		float strand = textureLod(weather_noise, vec2(bearing * 4.0 + t * 0.0004,
				p.y * 0.0007 + TIME * 0.05), 0.0).b;
		float thin = textureLod(weather_noise, vec2(bearing * 11.0, p.y * 0.0016 + TIME * 0.12), 0.0).b;
		float streak = smoothstep(0.25, 0.8, strand * 0.65 + thin * 0.35) * 1.4 + 0.25;
		// Close by, the streaks around the camera take over.
		float amount = smoothstep(0.1, 0.65, rain) * streak * seg * smoothstep(30.0, 320.0, t)
				* (1.0 - smoothstep(weather_map.z - 80.0, weather_map.z + 40.0, p.y));
		float lit = 1.0 - sun_blocked(p);
		depth_sum += amount;
		lit_sum += amount * lit;
		bow_sum += rain * min(seg, 220.0) * lit * smoothstep(10.0, 80.0, t);
	}
	if (depth_sum > 0.0) {
		float veil = 1.0 - exp(-depth_sum * 0.0045);
		float lit = lit_sum / depth_sum;
		vec3 rain_paint = mix(curtain_color, curtain_lit_color,
				lit * (0.08 + 0.4 * pow(max(dot(dir, sun), 0.0), 3.0)));
		col = mix(col, rain_paint, min(veil, 0.9));
	}
	// A bow needs sunlit drops in front of the eye and the sun behind.
	float drops = 1.0 - exp(-bow_sum * 0.05);
	if (drops > 0.0) {
		vec3 bow = rainbow_colour(dir);
		float power = drops * rainbow_strength * (1.0 - sun_blocked(eye) * 0.7);
		col = mix(col, col * 0.55 + bow, clamp(dot(bow, vec3(0.6)) * power, 0.0, 0.8));
	}
	ALBEDO = col;
}
