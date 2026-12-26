// Things that hang in the air: pollen, seeds, glittering frost, soot, and the swarms over water
// and hives. One mesh of small cards, moved wholly on the graphics card. Motes live in a box that
// wraps around the camera and fade toward its sides and close to the eye; a swarm stays at its
// place and shrinks with the distance. Nothing starts or ends in sight.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled;

uniform vec3 color_a : source_color = vec3(1.0, 0.95, 0.8);
uniform vec3 color_b : source_color = vec3(1.0, 0.9, 0.7);
// Side of the wrapping box (m).
uniform vec3 box = vec3(24.0, 9.0, 24.0);
// Metres the wind has carried the motes so far, added up by AirMotes.
uniform vec3 carried = vec3(0.0);
// Size of the smallest and of the largest one (m).
uniform vec2 size = vec2(0.008, 0.016);
// 0 round grain, 1 feathered seed, 2 flat flake that flashes as it turns, 3 insect.
uniform int shape = 0;
uniform float strength : hint_range(0.0, 1.0) = 0.7;
uniform float shown : hint_range(0.0, 1.0) = 1.0;
// How strongly a light behind them shines through.
uniform float through = 1.5;
// Light it keeps in the shade, where only a glint of the sky reaches it.
uniform float shine : hint_range(0.0, 1.0) = 0.0;
// Metres each one wanders around its line.
uniform float wander = 0.25;
// Radius and height of a swarm (m); zero makes free motes.
uniform vec2 swarm = vec2(0.0);
uniform float swarm_reach = 30.0;

varying flat vec3 tint;
varying flat float glint;
varying flat float solid;
varying flat float turn_of;

float hash(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

void vertex() {
	float id = float(INSTANCE_ID) + 1.0;
	vec3 own = vec3(hash(id), hash(id + 17.3), hash(id + 41.7));
	float phase = own.x * 40.0;
	vec3 eye = CAMERA_POSITION_WORLD;
	vec3 at;
	if (swarm.x > 0.0) {
		// Three slow turns out of step make a path that never looks like a circle.
		float pace = 0.7 + own.y * 0.9;
		vec3 path = vec3(
			sin(TIME * pace + phase) * 0.6 + sin(TIME * pace * 2.7 + phase * 1.3) * 0.3,
			sin(TIME * pace * 1.3 + phase * 2.1) * 0.6 + sin(TIME * pace * 3.1 + phase) * 0.25,
			cos(TIME * pace * 0.9 + phase * 1.7) * 0.6 + sin(TIME * pace * 2.3 + phase * 0.7) * 0.3);
		at = MODEL_MATRIX[3].xyz + path * vec3(swarm.x, swarm.y, swarm.x) * (0.35 + own.z * 0.8);
		solid = 1.0 - smoothstep(swarm_reach * 0.6, swarm_reach, distance(at, eye));
	} else {
		vec3 local = fract(own + (carried - eye) / box) - 0.5;
		at = eye + local * box;
		vec3 side = abs(local) * 2.0;
		solid = 1.0 - smoothstep(0.6, 0.98, max(max(side.x, side.y), side.z));
		at += vec3(
			sin(TIME * (0.5 + own.y * 0.4) + phase),
			sin(TIME * (0.4 + own.z * 0.5) + phase * 1.7) * 0.6,
			cos(TIME * (0.45 + own.x * 0.4) + phase * 0.6)) * wander;
	}
	solid *= smoothstep(0.6, 1.6, distance(at, eye)) * shown;
	float wide = mix(size.x, size.y, hash(id + 71.0));
	// Under a pixel it would flicker: it keeps its width and pays with its strength.
	float far = distance(at, eye);
	float pixel = far * 2.0 / (PROJECTION_MATRIX[1][1] * -VIEWPORT_SIZE.y);
	pixel = abs(pixel) * 2.2;
	float drawn = max(wide, pixel);
	solid *= sqrt(clamp(wide / drawn, 0.0, 1.0));
	turn_of = TIME * (own.y - 0.5) * 1.6 + phase;
	vec2 card = VERTEX.xy * drawn * step(0.001, solid);
	float c = cos(turn_of);
	float s = sin(turn_of);
	card = vec2(card.x * c - card.y * s, card.x * s + card.y * c);
	glint = 1.0;
	if (shape == 2) {
		float flash = sin(TIME * (1.5 + own.z * 2.0) + phase);
		glint = 0.2 + 3.0 * pow(max(flash, 0.0), 14.0);
	}
	tint = mix(color_a, color_b, own.z);
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz + vec3(card, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
	// Already in view space.
	MODELVIEW_MATRIX = mat4(1.0);
	MODELVIEW_NORMAL_MATRIX = mat3(1.0);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float d = length(p);
	float body;
	if (shape == 1) {
		// A parachute of hairs around a small dark seed.
		float a = atan(p.y, p.x);
		float hairs = pow(abs(cos(a * 5.5)), 6.0) * smoothstep(1.0, 0.75, d) * 0.7;
		body = max(hairs, smoothstep(0.2, 0.08, d));
	} else if (shape == 3) {
		// A dark body between two blurred wings.
		float trunk = smoothstep(1.0, 0.7, length(p * vec2(1.4, 3.2)));
		float wings = smoothstep(1.0, 0.3, length((p - vec2(0.0, 0.0)) * vec2(2.2, 1.1))) * 0.3;
		body = max(trunk, wings);
	} else {
		body = smoothstep(1.0, 0.45, d);
	}
	ALBEDO = tint;
	ALPHA = clamp(body * strength * solid * min(glint, 1.0), 0.0, 1.0);
	EMISSION = tint * (max(glint - 1.0, 0.0) * 0.35 + shine);
	ROUGHNESS = 1.0;
}

void light() {
	// Lit from any side, and brighter with the sun behind: what makes dust show in a beam.
	float behind = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 4.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (0.55 + through * behind) / PI;
}
