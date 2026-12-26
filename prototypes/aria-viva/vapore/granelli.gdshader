// PROTOTYPE - NOT FOR PRODUCTION
// Motes: one triangle each, they shine only where the sun arrives.
shader_type spatial;
render_mode blend_add, cull_disabled, depth_draw_never, ambient_light_disabled, fog_disabled,
		specular_disabled, skip_vertex_transform;

uniform vec3 box_from;
uniform vec3 box_size = vec3(8.0, 4.0, 8.0);
// Real radius (m) and the smallest radius drawn (points of the screen).
uniform float radius = 0.0025;
uniform float least = 1.0;
uniform float gain = 1.0;
uniform vec3 tint = vec3(1.0, 0.9, 0.75);
uniform float seconds = 0.0;
// Drift of the air (m/s) and how far the slow curls carry a mote (m).
uniform vec3 drift = vec3(0.03, -0.012, 0.02);
uniform float sway = 0.35;
varying flat float power;

vec3 shear(vec3 q, float k, float a, float f) {
	q.x += a * sin(k * q.y + f + 1.3 * sin(0.7 * k * q.z - 0.6 * f));
	q.y += a * sin(k * q.z + 1.7 * f + 1.3 * sin(0.7 * k * q.x + 0.4 * f));
	q.z += a * sin(k * q.x - 1.3 * f + 1.3 * sin(0.7 * k * q.y + 0.8 * f));
	return q;
}

void vertex() {
	// INSTANCE_CUSTOM: place in the box 0..1, own number 0..1. The same volume-preserving shears
	// of the puffs move the motes: evenly spread they start and evenly spread they stay.
	vec3 p = box_from + mod(INSTANCE_CUSTOM.xyz * box_size + drift * seconds, box_size);
	vec3 edge = min(p - box_from, box_from + box_size - p);
	float fade = smoothstep(0.0, 0.25, min(edge.x, min(edge.y, edge.z)));
	p = shear(p, 1.1, sway * 0.6, 0.11 * seconds);
	p = shear(p, 2.9, sway * 0.25, 0.23 * seconds + 1.0);
	float own = fract(INSTANCE_CUSTOM.w * 7.31);
	float r = radius * mix(0.5, 1.6, own * own);
	vec3 v = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	float away = max(-v.z, 1e-3);
	// Radius on the screen in points; never under `least`, and then dimmer by the same area.
	float points = r * abs(PROJECTION_MATRIX[1][1]) * 0.5 * VIEWPORT_SIZE.y / away;
	float drawn = max(points, least);
	power = fade * (points * points) / (drawn * drawn) * smoothstep(0.15, 0.6, away);
	// Flat flakes that tumble: they catch the light at times.
	float roll = sin(seconds * mix(0.4, 1.5, INSTANCE_CUSTOM.w) + 40.0 * INSTANCE_CUSTOM.w);
	power *= mix(0.45, 1.75, roll * roll);
	v.xy += VERTEX.xy * (r * drawn / points);
	VERTEX = v;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	// The triangle holds the unit circle: UV is the place in it.
	float u = max(1.0 - dot(UV, UV), 0.0);
	ALBEDO = tint * (3.0 * u * u * power * gain);
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		// Dust throws the light mostly ahead: brighter looking toward the sun. Same two lobes as
		// the air, 4 pi so that an even phase would be 1; ATTENUATION is the shadow of the sun.
		float c = -dot(VIEW, LIGHT);
		float d = 1.0 + 0.36 - 1.2 * c;
		float ahead = 0.64 / (d * sqrt(d));
		DIFFUSE_LIGHT += ATTENUATION * LIGHT_COLOR * mix(ahead, 1.0, 0.35);
	}
}
