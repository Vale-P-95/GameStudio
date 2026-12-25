#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// One step of the weather map. The map is periodic (world space, toroidal).
// sky:    r vapour, g cloud water, b rain rate, a storm charge
// ground: r wetness, g puddle water, b and a unused

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(set = 0, binding = 0) uniform sampler2D sky_in;
layout(set = 0, binding = 1) uniform sampler2D ground_in;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2D sky_out;
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image2D ground_out;

layout(push_constant, std430) uniform Params {
	vec4 step_info; // x dt (s), y sim time (s), z humidity, w instability
	vec4 wind;      // xy wind (m/s), z map size (m), w reset flag
	vec4 stamps[4]; // xy centre (m), z radius (m), w strength (+ storm, - clear)
} p;

float hash(vec2 c) {
	vec3 q = fract(vec3(c.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Value noise that repeats every `period` cells, so the map has no seam.
float noise(vec2 x, float period) {
	vec2 i = floor(x);
	vec2 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash(mod(i, period));
	float b = hash(mod(i + vec2(1.0, 0.0), period));
	float c = hash(mod(i + vec2(0.0, 1.0), period));
	float d = hash(mod(i + vec2(1.0, 1.0), period));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Rising air: where clouds are born. It travels with the wind and slowly changes shape.
float updraft(vec2 uv, float t) {
	vec2 carried = uv - p.wind.xy * t / p.wind.z;
	float a = noise(carried * 6.0 + vec2(t * 0.004, 0.0), 6.0);
	float b = noise(carried * 11.0 - vec2(0.0, t * 0.007) + 17.3, 11.0);
	float c = noise(carried * 23.0 + vec2(t * 0.011) + 5.1, 23.0);
	return a * 0.55 + b * 0.3 + c * 0.15;
}

float toward(float value, float target, float tau, float dt) {
	return mix(target, value, exp(-dt / tau));
}

void main() {
	ivec2 size = imageSize(sky_out);
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	vec2 uv = (vec2(cell) + 0.5) / vec2(size);
	float dt = p.step_info.x;
	float t = p.step_info.y;
	float humidity = p.step_info.z;
	float instability = p.step_info.w;

	float rise = updraft(uv, t);
	float born = clamp((rise - 0.5) * 3.2 * instability + (humidity - 0.5) * 1.8, 0.0, 1.0);

	if (p.wind.w > 0.5) {
		imageStore(sky_out, cell, vec4(humidity, born * 0.8, 0.0, 0.0));
		imageStore(ground_out, cell, vec4(0.0));
		return;
	}

	// Semi-Lagrangian advection: fetch the air that is arriving here.
	vec4 sky = textureLod(sky_in, uv - p.wind.xy * dt / p.wind.z, 0.0);
	vec4 ground = textureLod(ground_in, uv, 0.0);
	float vapour = sky.r;
	float cloud = sky.g;
	float rain = sky.b;
	float storm = sky.a;

	// The air recovers its humidity; wet land gives some back.
	vapour = toward(vapour, humidity + ground.r * 0.08, 90.0, dt);
	float target = born * smoothstep(0.1, 0.5, vapour);
	cloud = toward(cloud, target, target > cloud ? 35.0 : 45.0, dt);
	float rain_target = smoothstep(0.62, 0.92, cloud) * smoothstep(0.25, 0.55, vapour);
	rain = toward(rain, rain_target, 12.0, dt);
	// Raining spends the water: the cell exhausts itself and dissolves.
	vapour -= rain * dt * 0.006;
	float charge = smoothstep(0.75, 0.95, cloud) * smoothstep(0.5, 0.9, rain);
	storm = toward(storm, charge, charge > storm ? 25.0 : 15.0, dt);

	// The director: forced storms and forced clear air.
	for (int i = 0; i < 4; i++) {
		vec4 s = p.stamps[i];
		if (s.z <= 0.0 || s.w == 0.0) {
			continue;
		}
		vec2 away = uv * p.wind.z - s.xy;
		away -= p.wind.z * round(away / p.wind.z);
		// A ragged rim, so a forced storm is not a disc.
		vec2 carried = uv - p.wind.xy * t / p.wind.z;
		float rag = (noise(carried * 17.0, 17.0) - 0.5) * 0.7
				+ (noise(carried * 41.0 + 3.0, 41.0) - 0.5) * 0.35;
		float k = smoothstep(1.0, 0.45, length(away) / s.z + rag) * abs(s.w);
		if (k <= 0.0) {
			continue;
		}
		if (s.w > 0.0) {
			vapour = toward(vapour, 1.0, 6.0 / k, dt);
			cloud = toward(cloud, 0.82 + 0.3 * rise, 7.0 / k, dt);
			rain = toward(rain, smoothstep(0.35, 0.9, k), 9.0, dt);
			storm = toward(storm, smoothstep(0.6, 1.0, k), 10.0, dt);
		} else {
			cloud = toward(cloud, 0.0, 1.5 / k, dt);
			rain = toward(rain, 0.0, 4.0 / k, dt);
			storm = toward(storm, 0.0, 4.0 / k, dt);
		}
	}

	// The land: soaks fast, dries slowly, faster under open sky.
	float open_sky = 1.0 - smoothstep(0.1, 0.6, cloud);
	float wet = ground.r + dt * (rain * 0.07 - (0.0008 + 0.0022 * open_sky) * step(rain, 0.05));
	float puddle = ground.g
			+ dt * (max(rain - 0.2, 0.0) * 0.045 - (0.0006 + 0.0016 * open_sky) * step(rain, 0.05));

	imageStore(sky_out, cell, clamp(vec4(vapour, cloud, rain, storm), 0.0, 1.0));
	imageStore(ground_out, cell, clamp(vec4(wet, puddle, 0.0, 0.0), 0.0, 1.0));
}
