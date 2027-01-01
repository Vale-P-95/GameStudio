shader_type spatial;
// A room behind a window that has none: the wall stays full, and the depth is worked out here.
// A ray goes from the eye through the pane into a box: walls of old plaster, boards, two beams, a
// curtain tied to one side. Only the open sky lights it: the sun would draw the shadow of the eaves
// on the pane and give the trick away.
render_mode specular_schlick_ggx;

// Half width, height and depth of the room (m), with the pane in the middle of its front.
uniform vec3 room = vec3(1.7, 2.5, 3.0);
// How high over the floor the sill and the middle of the pane are (m).
const float SILL = 0.95;
const float MIDDLE = 1.40;
// Metres in one unit of the unwrapping, which starts from the sill and runs downwards.
const float UNIT = 0.7;
uniform vec3 plaster : source_color = vec3(0.56, 0.49, 0.40);
uniform vec3 wood : source_color = vec3(0.26, 0.18, 0.12);
uniform vec3 linen : source_color = vec3(0.62, 0.57, 0.47);
// How much of the sky over the wall reaches what is right behind the pane.
uniform float let_in = 0.7;

varying vec3 at;
varying vec3 eye;

void vertex() {
	vec3 out_way = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), out_way));
	vec3 here = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to_eye = here - CAMERA_POSITION_WORLD;
	at = vec3(UV.x * UNIT, SILL + (1.0 - UV.y) * UNIT, 0.0);
	eye = vec3(dot(to_eye, side), to_eye.y, -dot(to_eye, out_way));
}

float grain(vec2 p) {
	return sin(p.x * 7.1 + 2.0 * sin(p.y * 3.3)) * sin(p.y * 5.7 + 1.6 * sin(p.x * 4.1));
}

void fragment() {
	vec3 way = normalize(eye);
	way.z = max(way.z, 0.02);
	vec3 from = at;
	vec3 wall = vec3(way.x > 0.0 ? room.x : -room.x, way.y > 0.0 ? room.y : 0.0, room.z);
	way += vec3(lessThan(abs(way), vec3(1e-4))) * 2e-4;
	vec3 far = (wall - from) / way;
	float walk = min(far.x, min(far.y, far.z));
	vec3 hit = from + way * walk;
	vec3 colour = plaster * (0.92 + 0.10 * grain(hit.xy + hit.z));
	if (walk == far.y) {
		// Boards, overhead and underfoot, with the dark of the joints.
		float board = abs(fract(hit.x / 0.19) - 0.5);
		colour = wood * (0.85 + 0.25 * sin(floor(hit.x / 0.19) * 2.7)) * smoothstep(0.5, 0.44, board);
	}
	// Two beams across, just under the ceiling.
	for (int i = 0; i < 2; i++) {
		float beam = (0.75 + 1.3 * float(i) - from.z) / way.z;
		vec3 there = from + way * beam;
		if (beam < walk && there.y > room.y - 0.24) {
			walk = beam;
			hit = there;
			colour = wood * 0.8;
		}
	}
	// The sky comes in from the pane and dies with the distance from it.
	float gone = length(hit - vec3(0.0, MIDDLE, -0.15));
	float light = let_in / (0.6 + 1.5 * gone * gone);
	// A linen curtain gathered on one side, a hand behind the pane.
	vec3 cloth = from + way * (0.07 / way.z);
	float hang = cloth.x + 0.22 + 0.10 * smoothstep(1.9, 1.1, cloth.y);
	float fold = sin(cloth.x * 74.0 + 1.5 * sin(cloth.y * 2.3));
	float drawn = smoothstep(0.006, -0.006, hang);
	colour = mix(colour * light, linen * let_in * (0.62 + 0.26 * fold) * 0.9, drawn);
	ALBEDO = colour;
	// Blown glass, never quite flat.
	ROUGHNESS = 0.10;
	SPECULAR = 0.5;
	NORMAL = normalize(NORMAL + 0.018 * (TANGENT * grain(at.xy * 1.7) + BINORMAL * grain(at.yx * 1.3 + 4.0)));
}

void light() {
	// Lanterns count, the sun does not.
	if (!LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI;
	}
}
