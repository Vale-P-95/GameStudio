// PROTOTYPE - NOT FOR PRODUCTION
// Pixel half of the ground. RELIEF SPLIT BY SCALE: the mesh carries the height at the mip its grid
// can hold; here a short march finds what the mesh left out, the full height around its surface.

#include "res://luce/relief_light.gdshaderinc"

uniform int march_steps = 6;          // 0 = mesh only
uniform int spare_steps = 5;           // only for rays that leave the edge of a stone
uniform float margin = 0.003;
uniform float leftover = 0.028;       // metres the full height may stray from the mesh
uniform vec2 march_fade = vec2(9.0, 14.0);
uniform bool horizon_on = true;
uniform int view_mode = 0;            // 2 = grey clay, 4 and 5 = holes, 6 = reads / 20

varying vec3 v_world;                 // on the mesh
varying float v_lift;                 // metres of relief the mesh already has here
varying vec4 v_lo;
varying vec4 v_hi;
varying vec3 v_plain;                 // view space normal of the smooth ground

// Metres between the ray at `t` and the full surface.
float lift_over(Pick p, vec2 xz, vec3 eye, float rate, float t, float foot, float strength) {
	return v_lift - rate * t - joined(two_levels(p, xz + eye.xz * t, foot)) * strength;
}

void paint(vec3 camera, mat4 view, out vec3 albedo, out vec3 normal, out float rough, out float sky,
		out vec3 where, out float reads, out vec4 low, out vec4 high, out vec3 plain) {
	vec2 xz = v_world.xz;
	vec2 dx = dFdx(xz);
	vec2 dy = dFdy(xz);
	vec3 n = terrain_normal(xz);
	Pick p = pick_ground(xz);
	float strength = relief_strength(xz);
	float away = distance(v_world, camera);
	// One height texel or one pixel, whichever is larger; between the two axes of the footprint.
	float foot = max(sqrt(max(length(cross(vec3(dx, 0.0), vec3(dy, 0.0))), 1e-12)), 0.0015);
	reads = 0.0;
	float near = 1.0 - smoothstep(march_fade.x, march_fade.y, away);
	where = v_world;
	vec3 eye = (v_world - camera) / away;
	if (march_steps > 0 && near > 0.0 && strength > 0.0) {
		// Metres the ray sinks towards the smooth ground, per metre walked.
		float rate = max(-(eye.y + dot(n.xz, eye.xz) / n.y), 0.02);
		// How far the mesh is from the truth right here says how far to look around.
		float off = abs(lift_over(p, xz, eye, rate, 0.0, foot, strength));
		reads += 1.0;
		float span = min(min(1.5 * off + margin, leftover) * near / rate, 0.16);
		int steps = clamp(int(ceil(span / 0.014)), 3, march_steps);
		float dt = 2.0 * span / float(steps);
		float t = -span;
		float gap = lift_over(p, xz, eye, rate, t, foot, strength);
		reads += 1.0;
		// Begun inside a stone the mesh had rounded off: step back out of it.
		for (int i = 0; i < 2 && gap <= 0.0; i++) {
			t -= dt;
			gap = lift_over(p, xz, eye, rate, t, foot, strength);
			reads += 1.0;
		}
		float hit = t;
		float gap_before = gap;
		// Past the edge of a stone the ray flies on to the next one: a few longer steps.
		int more = near > 0.5 ? spare_steps : 0;
		for (int i = 0; i < steps + more && gap > 0.0; i++) {
			if (i >= steps) {
				dt *= 1.35;
			}
			t += dt;
			gap_before = gap;
			gap = lift_over(p, xz, eye, rate, t, foot, strength);
			reads += 1.0;
			hit = t;
		}
		if (gap <= 0.0 && gap_before > 0.0) {
			// Two secant steps inside the interval that holds the surface.
			hit = t - dt * gap / (gap - gap_before);
			float middle = lift_over(p, xz, eye, rate, hit, foot, strength);
			reads += 1.0;
			float left = t - hit;
			hit = middle <= 0.0
					? hit - (dt - left) * middle / (middle - gap_before)
					: hit + left * middle / (middle - gap);
		}
		where = v_world + eye * hit;
		xz = where.xz;
	}
	vec2 l = two_levels(p, xz, foot);
	float a = clamp(0.5 + (l.x - l.y) / (2.0 * 0.0035 + 2.0 * foot), 0.0, 1.0);
	vec4 colour = vec4(0.0);
	vec4 bent = vec4(0.0);
	low = vec4(0.0);
	high = vec4(0.0);
	for (int k = 0; k < 2; k++) {
		float w = k == 0 ? a : 1.0 - a;
		if (w <= 0.0) {
			continue;
		}
		int id = p.id[k];
		float m = 1.0 / tile[id];
		vec3 uv = vec3(xz * m, float(id));
		colour += textureGrad(colours, uv, dx * m, dy * m) * w;
		bent += textureGrad(normals, uv, dx * m, dy * m) * w;
		if (horizon_on) {
			vec4 lo = textureGrad(horizon0, uv, dx * m, dy * m);
			vec4 hi = textureGrad(horizon1, uv, dx * m, dy * m);
			low += lo * lo * (2.0 * w);
			high += hi * hi * (2.0 * w);
		}
	}
	sky = horizon_on ? relief_sky(low, high) : 1.0;
	vec3 t_n = bent.xyz * 2.0 - 1.0;
	// Frame of the SMOOTH ground: the map already holds the big shapes the mesh has.
	vec3 tx = normalize(vec3(n.y, -n.x, 0.0));
	vec3 tz = normalize(cross(tx, n));
	normal = normalize(mat3(view) * (tx * t_n.x - tz * t_n.y + n * max(t_n.z, 0.05)));
	plain = normalize(mat3(view) * n);
	albedo = colour.rgb;
	rough = clamp(bent.a, 0.3, 1.0);
	if (view_mode == 2) {
		albedo = vec3(0.42);
	}
}

float ground_sun(mat4 view, vec3 light) {
	if (!horizon_on) {
		return 1.0;
	}
	vec3 n = v_plain;
	vec3 tx = normalize(mat3(view) * vec3(1.0, 0.0, 0.0));
	tx = normalize(tx - n * dot(tx, n));
	vec3 tz = cross(tx, n);
	return relief_sun(v_lo, v_hi, relief_to_texture(light, tx, tz, n), RELIEF_SOFT + 0.03);
}

// Lambert and a GGX highlight, the same for every technique.
void ground_light(vec3 n, vec3 l, vec3 v, float rough, float share, vec3 colour,
		inout vec3 diffuse, inout vec3 specular, float amount) {
	float nl = max(dot(n, l), 0.0) * share;
	diffuse += colour * nl / PI;
	vec3 h = normalize(l + v);
	float a2 = pow(rough, 4.0);
	float nh = max(dot(n, h), 0.0);
	float d = nh * nh * (a2 - 1.0) + 1.0;
	specular += colour * nl * amount * 0.04 * a2 / (PI * d * d) / max(4.0 * pow(max(dot(l, h), 0.1), 2.0) * (rough + 0.5), 0.1);
}
