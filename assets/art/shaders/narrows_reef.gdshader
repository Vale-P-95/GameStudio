// Sea stacks of the Narrows (tools/blender/rocks/make_narrows_rocks.py): the painted stone of
// storybook_stone.gdshader with the mark of the tide. Everything the high water reaches is dark
// and wet, with weed at the foot and a crust of barnacles in patches that ends where the water does;
// above it the spray keeps the stone dark, and only the crown dries.
// Vertex colour tints the stone; alpha 0 marks a barnacle.
shader_type spatial;

#include "res://assets/art/shaders/library_rock.gdshaderinc"

uniform vec3 stone_color : source_color = vec3(0.52, 0.56, 0.63);
uniform vec3 deep_color : source_color = vec3(0.38, 0.42, 0.52);
uniform vec3 wet_color : source_color = vec3(0.40, 0.44, 0.60);
uniform vec3 weed_color : source_color = vec3(0.09, 0.24, 0.23);
uniform vec3 shell_color : source_color = vec3(0.76, 0.70, 0.68);
uniform vec3 ink_color : source_color = vec3(0.29, 0.188, 0.129);
uniform float ink_strength : hint_range(0.0, 1.0) = 0.55;
// Height of the low sea and how far over it the high water comes (m).
uniform float sea = 10.0;
uniform float tide = 0.75;
// The spray darkens the stone this far over the high water (m).
uniform float spray = 1.1;
// Share of the washed rock under barnacles.
uniform float crust : hint_range(0.0, 1.0) = 0.45;

uniform vec3 shadow_tint : source_color = vec3(0.46, 0.46, 0.82);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.36, 1.27, 1.10);

varying vec3 world;
varying vec3 v_face;

float hash3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x), mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x), mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

const mat3 TILT = mat3(vec3(0.60, 0.64, -0.48), vec3(-0.80, 0.48, -0.36), vec3(0.0, 0.60, 0.80));

// Barnacles of one size over the rock: x how much shell, y the dark mouth; `lean` turns the normal
// around each little cone. One lies in each cell of `side` metres, so two sizes together make a crust.
vec2 barnacles(vec3 p, float side, float share, inout vec3 lean) {
	// Turned and bent, so the cells never show as rows on a flat face.
	p += (vec3(noise3(p * 6.0), noise3(p * 6.0 + 9.0), noise3(p * 6.0 + 21.0)) - 0.5) * 0.05;
	vec3 cell = TILT * p / side;
	vec3 id = floor(cell);
	vec3 luck = vec3(hash3(id), hash3(id + 17.3), hash3(id + 41.9));
	float size = mix(0.30, 0.50, luck.y);
	vec3 off = fract(cell) - 0.5 - (luck - 0.5) * (1.0 - 2.0 * size);
	float far = length(off) / size;
	float shell = (1.0 - smoothstep(0.86, 1.0, far)) * step(luck.z * 0.999, share);
	lean += (transpose(TILT) * normalize(off + 1e-4)) * shell * smoothstep(0.30, 0.45, far);
	return vec2(shell, shell * (1.0 - smoothstep(0.24, 0.36, far)));
}

// A round distance gives the cells of a turtle shell; this one splits along slanted flat planes.
float slab(vec3 d) {
	d = abs(TILT * d);
	return max(max(d.x, d.y), d.z) + 0.25 * (d.x + d.y + d.z);
}

// The broken faces of the stone: blocks of a little less than a metre, each a plane leaning its own way. Gives the
// lean in xyz and, in w, how near the edge between two blocks is (0 on it).
vec4 broken(vec3 p, out float tone) {
	p += (vec3(noise3(p * 1.7), noise3(p * 1.7 + 5.0), noise3(p * 1.7 + 11.0)) - 0.5) * 0.35;
	p *= vec3(1.5, 1.15, 1.5);
	vec3 base = floor(p - 0.5);
	float first = 9.0;
	float second = 9.0;
	vec3 mine = vec3(0.0);
	for (int i = 0; i < 8; i++) {
		vec3 id = base + vec3(float(i & 1), float((i >> 1) & 1), float((i >> 2) & 1));
		vec3 luck = vec3(hash3(id), hash3(id + 13.7), hash3(id + 29.1));
		float far = slab(p - id - 0.5 - (luck - 0.5) * 0.7);
		if (far < first) {
			second = first;
			first = far;
			mine = luck;
		} else {
			second = min(second, far);
		}
	}
	tone = mine.x;
	return vec4(mine.yzx * 2.0 - 1.0, second - first);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = rock_turn(MODEL_MATRIX) * rock_up(MODEL_MATRIX, NORMAL);
}

void fragment() {
	float broad = noise3(world * 1.7);
	float over = world.y - sea + (broad - 0.5) * 0.45;
	bool shell = COLOR.a < 0.5;
	if (shell && over > tide) {
		discard;
	}
	float wash = noise3(world * 2.1) * 0.6 + noise3(world * 6.3) * 0.4;
	vec3 paint = mix(deep_color, stone_color, smoothstep(0.22, 0.62, wash));
	// The strokes, the cracks and the planes give way to the breaks of a rock of the library.
	float pen = 1.0 - library_share;
	// Hatching strokes that follow the stone, as in a pen drawing.
	float stroke = noise3(vec3((world.x + world.z) * 3.0, world.y * 22.0, world.z * 2.0));
	paint *= 1.0 - 0.10 * smoothstep(0.62, 0.78, stroke) * pen;
	paint *= mix(1.0, 0.92 + 0.16 * noise3(world * 19.0), pen);
	// Cracks: thin wandering lines, mostly upright, with a worn pale lip beside them.
	vec3 grid = vec3(world.x * 1.25, world.y * 0.62, world.z * 1.25);
	float split = abs(noise3(grid + 3.0 + noise3(world * 3.4) * 0.35) - 0.5);
	float bed = abs(noise3(vec3(world.x * 0.5, world.y * 1.9, world.z * 0.5) + 31.0) - 0.5);
	split = min(split, bed + 0.004 + 0.03 * wash);
	// They open and close along their way: whole lines would look drawn with a marker.
	split += 0.030 * smoothstep(0.42, 0.62, noise3(world * 2.3 + 50.0));
	split += (noise3(world * 14.0) - 0.5) * 0.008;
	float near = (1.0 - smoothstep(18.0, 45.0, length(VERTEX))) * pen;
	paint *= 1.0 + 0.16 * (smoothstep(0.010, 0.018, split) - smoothstep(0.03, 0.07, split)) * near;
	paint = mix(paint, ink_color * 0.75, (1.0 - smoothstep(0.002, 0.010, split)) * 0.32 * near);
	float tone;
	vec4 plane = broken(world, tone);
	paint *= 0.62 + 0.50 * mix(tone, 0.5, library_share * 0.7);
	paint *= 1.0 + 0.10 * near * (smoothstep(0.03, 0.06, plane.w) - smoothstep(0.08, 0.15, plane.w));
	paint = mix(paint, ink_color * 0.6, (1.0 - smoothstep(0.0, 0.025, plane.w)) * 0.45 * near * smoothstep(0.52, 0.64, noise3(world * 2.9 + 40.0)));
	vec3 bump = vec3(0.0);
	float sunlit = 1.0;
	float height = 0.5;
	if (library_share > 0.0) {
		vec3 sight = -VIEW * mat3(VIEW_MATRIX);
		vec4 rock = library_rock(world, v_face, sight, sun_glint.xyz, length(VERTEX), bump, sunlit);
		// The barnacles modelled on the stone are painted over below.
		paint = rock_paint(paint, rock);
		height = mix(0.5, rock.a, library_share);
	}
	float wet = 1.0 - smoothstep(tide - 0.12, tide + 0.10, over);
	float weed = (1.0 - smoothstep(0.12, 0.42, over)) * smoothstep(0.35, 0.55, noise3(world * 5.0));
	float damp = 1.0 - smoothstep(tide, tide + spray, over + (wash - 0.5) * 0.8);
	paint = mix(paint, paint * vec3(0.62, 0.62, 0.74), damp);
	paint = mix(paint, paint * wet_color * 1.35, wet);
	paint *= COLOR.rgb;
	paint = mix(paint, weed_color * (0.6 + 0.8 * noise3(world * 23.0)), weed * wet * 0.8);
	// The crust: patches from the foot to the mark of the high water, never above it.
	float eye = length(VERTEX);
	float patches = noise3(world * 1.9 + 7.0) * 0.65 + noise3(world * 5.0 + 3.0) * 0.35;
	float held = smoothstep(0.94 - crust, 1.08 - crust, patches);
	held *= 1.0 - smoothstep(tide - 0.16, tide - 0.02, over + (noise3(world * 7.0) - 0.5) * 0.3);
	held *= smoothstep(-0.35, -0.10, over);
	// The crust holds on what stands out: the breaks stay bare.
	held *= mix(1.0, smoothstep(0.15, 0.45, height), library_share);
	vec3 lean = vec3(0.0);
	vec2 big = barnacles(world, 0.115, held * 0.75, lean);
	vec3 turned = vec3(0.0);
	vec2 small = barnacles(world.zxy + 5.7, 0.062, held, turned);
	lean += turned.yzx * (1.0 - big.x);
	float cover = max(big.x, small.x);
	// Dead shells and lime hold the crust together between the live ones.
	paint = mix(paint, shell_color * vec3(0.25, 0.27, 0.34), held * 0.6);
	float hue = 0.52 + 0.45 * hash3(floor(world / 0.09));
	paint = mix(paint, shell_color * hue, cover);
	paint = mix(paint, ink_color * 0.5, (big.x > 0.0 ? big.y : small.y) * 0.85);
	if (shell) {
		paint = shell_color * COLOR.rgb;
	}
	float rim = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float line = smoothstep(0.74, 0.90, rim) * (1.0 - smoothstep(14.0, 40.0, length(VERTEX)));
	ALBEDO = mix(paint, ink_color, line * ink_strength);
	ROUGHNESS = mix(mix(1.0, 0.75, damp), 0.38, wet * (1.0 - cover));
	SPECULAR = 0.35 * max(wet, damp * 0.6);
	lean *= shell ? 0.0 : 1.0 - smoothstep(10.0, 26.0, eye);
	lean += plane.xyz * (shell ? 0.0 : 0.62 * (1.0 - 0.7 * held) * (1.0 - 0.8 * library_share));
	lean += bump * (shell ? 0.0 : library_share * (1.0 - 0.6 * cover));
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(lean, 0.0)).xyz * 0.9);
	AO = shell ? 1.0 : rock_shade(mix(sunlit, 1.0, cover * 0.6));
	AO_LIGHT_AFFECT = 0.8 * library_share;
}

void light() {
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * seen;
	vec3 tone = mix(mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit)), light_tint, smoothstep(0.48, 0.78, lit));
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
