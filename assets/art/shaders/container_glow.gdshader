// The light a closed container keeps in (src/vfx/container_glow.gd): a gold line all round the
// edge of the lid, soft rays that leave it, and a glint on the metal every few seconds, larger with
// the distance so that it is still read from afar.
// UV2.x: 0 rays, 1 line, 2 glint. Rays and line: UV.x metres along the edge, UV.y 0 at the lid and
// 1 outside; NORMAL leaves the lid. Glint: VERTEX is the point that shines, UV the corner of its card (-1 to 1).
// Budget: one draw for each container, about 200 triangles, no textures, nothing on the processor.
shader_type spatial;
render_mode skip_vertex_transform, blend_premul_alpha, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 colour : source_color = vec3(1.0, 0.78, 0.36);
uniform float seam_energy = 2.0;
uniform float ray_energy = 0.6;
// What is left of the rays between the eye and the lid, which would veil it.
uniform float ray_in_front : hint_range(0.0, 1.0) = 0.25;
// Distances (m) between which the light is full and at its far level, and where it ends.
uniform vec2 near = vec2(4.0, 14.0);
uniform float far_level : hint_range(0.0, 1.0) = 0.55;
uniform vec2 seen_to = vec2(38.0, 48.0);
// How much the light hides what is behind it: without it gold is lost on snow and pale stone.
uniform float cover : hint_range(0.0, 1.0) = 0.45;

group_uniforms glint;
uniform vec3 glint_colour : source_color = vec3(1.0, 0.94, 0.77);
uniform float glint_energy = 2.4;
// Seconds between two glints and how long one lasts. The first has to divide 3600 (TIME wraps).
uniform vec2 glint_time = vec2(5.0, 0.9);
// Size (m) and how much it grows for each metre of distance.
uniform vec2 glint_size = vec2(0.2, 0.02);
uniform vec2 glint_from = vec2(5.0, 9.0);
uniform vec2 glint_to = vec2(55.0, 66.0);

// 0 = opened, off; above 1 while the lid lifts.
instance uniform float strength = 1.0;
// 0 to 1, so that neighbours do not shine together.
instance uniform float phase = 0.0;

varying flat float part;
varying float level;

float hash(float n) {
	return fract(sin(n * 127.1) * 43758.5453);
}

float flow(float x) {
	float i = floor(x);
	float f = x - i;
	return mix(hash(i), hash(i + 1.0), f * f * (3.0 - 2.0 * f));
}

void vertex() {
	part = UV2.x;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to_eye = CAMERA_POSITION_WORLD - world;
	float far = length(to_eye);
	vec3 view = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	if (part > 1.5) {
		float beat = fract(TIME / glint_time.x + phase) * glint_time.x / glint_time.y;
		float shine = beat < 1.0 ? sin(beat * PI) : 0.0;
		level = shine * min(strength, 1.0) * smoothstep(glint_from.x, glint_from.y, far)
				* (1.0 - smoothstep(glint_to.x, glint_to.y, far));
		float size = (glint_size.x + glint_size.y * far) * (0.55 + 0.45 * shine) * step(0.001, level);
		// A slow turn while it shines, and a step towards the eye, clear of the metal.
		float turn = (beat - 0.5) * 0.5;
		view.xy += mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * UV * size;
		view *= 1.0 - min(0.12, far * 0.5) / max(far, 0.001);
	} else {
		level = strength * mix(1.0, far_level, smoothstep(near.x, near.y, far))
				* (1.0 - smoothstep(seen_to.x, seen_to.y, far))
				* (0.86 + 0.14 * sin((TIME * 0.2 + phase) * TAU));
		if (part < 0.5) {
			float facing = dot(normalize(mat3(MODEL_MATRIX) * NORMAL), to_eye / max(far, 0.001));
			level *= mix(1.0, ray_in_front, smoothstep(-0.1, 0.5, facing));
		}
	}
	VERTEX = view;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec3 light = colour;
	float shown = 0.0;
	if (part > 1.5) {
		vec2 p = abs(UV);
		float star = max(1.0 - p.x, 0.0) * exp(-p.y * 26.0) + max(1.0 - p.y, 0.0) * exp(-p.x * 26.0);
		float heart = exp(-dot(UV, UV) * 22.0);
		shown = (star * star + heart) * glint_energy;
		shown *= 1.0 - smoothstep(0.75, 1.0, max(p.x, p.y));
		light = mix(colour, glint_colour, clamp(heart + star * 0.6, 0.0, 1.0));
	} else if (part > 0.5) {
		float across = abs(UV.y * 2.0 - 1.0);
		float uneven = 0.7 + 0.5 * flow(UV.x * 14.0 + phase * 40.0 + TIME * 0.35);
		shown = exp(-across * across * 9.0) * (1.0 - across) * uneven * seam_energy;
		light = mix(colour, glint_colour, 0.45 * exp(-across * across * 14.0));
	} else {
		float slow = TIME * 0.22;
		float beams = flow(UV.x * 11.0 + slow + phase * 40.0) * flow(UV.x * 27.0 - slow * 1.6);
		float fade = pow(max(1.0 - UV.y, 0.0), 1.7);
		shown = fade * (0.22 + 1.25 * beams) * ray_energy;
	}
	shown *= level;
	ALBEDO = light * shown;
	ALPHA = clamp(shown * cover, 0.0, 0.9);
}
