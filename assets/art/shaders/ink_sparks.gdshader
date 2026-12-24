// Magic that rises from living ink and from the fairy ring (src/vfx/ink_sparks.gd): gold sparks
// that twinkle and draw a tail as they spiral up, and a ring of light brushed on the ground.
// Every spark is computed here from TIME: no particle simulation on the CPU.
// Godot 4.7 Forward+. Budget: one draw, under 1000 triangles, one depth read on the ground ring.
// Vertex UV: x = across (-1..1), y = share of the tail (0 head). UV2: x = spark, y = part
// (0 tail, 1 head, 2 ground). Premultiplied alpha, so the gold reads on bright ground too.
shader_type spatial;
render_mode skip_vertex_transform, blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 core_color : source_color = vec3(1.0, 0.93, 0.66);
uniform vec3 gold_color : source_color = vec3(1.0, 0.70, 0.22);
uniform vec3 edge_color : source_color = vec3(0.80, 0.36, 0.08);
uniform float energy : hint_range(0.0, 6.0) = 2.0;
// 0 = gone, 1 = in full.
uniform float strength : hint_range(0.0, 1.0) = 1.0;
// The sparks rise between these distances from the middle (m).
uniform float inner_radius = 0.6;
uniform float outer_radius = 1.45;
uniform float rise = 1.3;
uniform float life = 4.5;
// Turns round the middle (radians per second).
uniform float swirl = 0.55;
// Seconds of path behind a spark that its tail shows.
uniform float tail = 0.55;
uniform float spark_size = 0.06;
uniform float ground_radius = 1.35;
uniform float ground_width = 0.45;

varying flat float part;
varying flat float own;
varying flat float shine;
varying vec2 at;

float cell(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float flow(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(cell(i), cell(i + vec2(1.0, 0.0)), f.x),
			mix(cell(i + vec2(0.0, 1.0)), cell(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Where a spark is at `age` 0..1 of its life. Each one spirals its own way and drifts downwind.
vec3 path(float id, float age) {
	float a = cell(vec2(id, 1.7));
	float b = cell(vec2(id, 9.2));
	float way = a > 0.72 ? -1.0 : 1.0;
	float turn = b * 6.283 + way * age * life * swirl * (0.6 + a * 0.8)
			+ sin(age * 11.0 + a * 6.0) * 0.22;
	float out_at = mix(inner_radius, outer_radius, a) + sin(age * 7.0 + b * 6.0) * 0.14;
	float up = 0.05 + age * rise * (0.35 + b * 0.75) + sin(age * 13.0 + a * 9.0) * 0.07;
	vec3 spot = vec3(cos(turn) * out_at, up, sin(turn) * out_at);
	spot.xz += wind_field.xy * wind_field.z * (0.25 + wind_field.w * 0.4) * age * age;
	return spot;
}

void vertex() {
	own = UV2.x;
	part = UV2.y;
	at = UV;
	if (part > 1.5) {
		shine = 1.0;
		VERTEX = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	} else {
		float age = fract(TIME / life + cell(vec2(own, 4.4)));
		float back = part < 0.5 ? max(age - UV.y * tail / life, 0.0) : age;
		vec3 here = (MODELVIEW_MATRIX * vec4(path(own, back), 1.0)).xyz;
		float twinkle = 0.5 + 0.5 * sin(TIME * (3.0 + cell(vec2(own, 2.2)) * 4.0) + own * 2.4);
		twinkle *= twinkle;
		shine = smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(0.68, 1.0, age)) * strength;
		if (part < 0.5) {
			vec3 ahead = (MODELVIEW_MATRIX * vec4(path(own, back + 0.012), 1.0)).xyz;
			vec3 side = cross(ahead - here, here);
			side = length(side) > 0.00001 ? normalize(side) : vec3(1.0, 0.0, 0.0);
			here += side * UV.x * spark_size * 0.22 * (1.0 - UV.y) * step(0.001, shine);
		} else {
			float size = spark_size * (0.55 + 0.9 * twinkle) * (0.7 + 0.6 * cell(vec2(own, 6.6)))
					* step(0.001, shine);
			float lean = sin(TIME * 0.9 + own) * 0.5;
			vec2 corner = mat2(vec2(cos(lean), sin(lean)), vec2(-sin(lean), cos(lean))) * UV;
			here.xy += corner * size;
			shine *= 0.65 + 0.35 * twinkle;
		}
		VERTEX = here;
	}
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec3 col = vec3(0.0);
	float alpha = 0.0;
	if (part < 0.5) {
		float across = 1.0 - abs(at.x);
		float fade = (1.0 - at.y) * (1.0 - at.y);
		alpha = smoothstep(0.0, 0.8, across) * fade * shine * 0.75;
		col = mix(edge_color, gold_color, smoothstep(0.2, 0.9, fade)) * energy * 0.75 * alpha;
		alpha *= 0.7;
	} else if (part < 1.5) {
		// A four-pointed glint with curved arms, a hot heart and a faint ink-gold halo.
		vec2 p = abs(at);
		float arms = 1.0 - smoothstep(0.55, 0.85, pow(p.x, 0.55) + pow(p.y, 0.55));
		float d = length(at);
		float heart = 1.0 - smoothstep(0.1, 0.26, d);
		float halo = pow(max(1.0 - d, 0.0), 2.5) * 0.35;
		float body = max(arms, heart);
		alpha = body * shine;
		col = mix(gold_color, core_color, heart) * energy * alpha
				+ edge_color * halo * shine * energy * (1.0 - body);
	} else {
		float depth = texture(depth_texture, SCREEN_UV).r;
		vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
		// Fades where rushes and stones stand just over it, so no hard cut shows.
		float soft = clamp((VERTEX.z - behind.z / behind.w) / 0.05, 0.0, 1.0);
		float out_at = at.x;
		float turn = at.y * 6.283;
		vec2 round_at = vec2(cos(turn), sin(turn)) * 3.0;
		float wander = (flow(round_at * 1.3 + vec2(TIME * 0.12, 0.0)) - 0.5) * 1.1;
		float wash = pow(max(1.0 - abs(out_at), 0.0), 2.0) * (0.55 + 0.45 * flow(round_at * 2.0 - TIME * 0.25));
		// Two brush strokes of ink-light that chase each other round the ring.
		float stroke = 0.0;
		for (int i = 0; i < 2; i++) {
			float way = i == 0 ? 1.0 : -1.0;
			float line = out_at - wander * way - sin(turn * 5.0 + way * TIME * 0.7) * 0.16;
			float dash = smoothstep(0.34, 0.72, flow(round_at * 1.7 + vec2(way * TIME * 0.35, float(i) * 7.0)));
			stroke = max(stroke, (1.0 - smoothstep(0.02, 0.11, abs(line))) * dash);
		}
		float pulse = 0.82 + 0.18 * sin(TIME * 1.4 + turn * 2.0);
		float light = (wash * 0.2 * (1.0 - stroke) + stroke * 0.75) * pulse * strength * soft;
		alpha = stroke * 0.5 * strength * soft;
		col = mix(edge_color, gold_color, clamp(stroke + wash * 0.6, 0.0, 1.0)) * light * energy * 0.8;
	}
	ALBEDO = col;
	ALPHA = clamp(alpha, 0.0, 1.0);
}
