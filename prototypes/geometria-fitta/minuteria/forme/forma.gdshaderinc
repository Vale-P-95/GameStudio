// PROTOTYPE - NOT FOR PRODUCTION
// Takes a vertex from the texture of the shapes and bends it towards the coarser mesh.
// INSTANCE_CUSTOM: shape, how far bent (0-1), chance, kind.

uniform sampler2D shapes : filter_nearest, repeat_disable;
uniform vec2 swell = vec2(1.0); // size of this mesh and of the coarser one: same outline area
uniform int newest = 0; // first vertex that the coarser mesh does not have

varying flat vec3 v_who; // shape, chance, kind + share of path
varying vec4 v_spot; // u, v, height over the ground of the shape, how hollow it is there

vec4 shape_vertex(int id, vec4 custom, out vec3 place, out vec3 normal) {
	int row = int(custom.x + 0.5);
	vec4 a = texelFetch(shapes, ivec2(id * 4, row), 0);
	vec4 b = texelFetch(shapes, ivec2(id * 4 + 1, row), 0);
	vec4 d = texelFetch(shapes, ivec2(id * 4 + 3, row), 0);
	place = a.xyz * swell.x;
	normal = b.xyz;
	if (id < newest) {
		place = mix(place, a.xyz * swell.y, custom.y);
	} else if (custom.y > 0.0) {
		vec4 c = texelFetch(shapes, ivec2(id * 4 + 2, row), 0);
		place = mix(place, c.xyz * swell.y, custom.y);
		normal = normalize(mix(normal, d.xyz, custom.y));
	}
	return vec4(b.w, d.w, place.y, a.w);
}

float shape_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1, 0), vec2(127.1, 311.7)),
			dot(i + vec2(0, 1), vec2(127.1, 311.7)), dot(i + 1.0, vec2(127.1, 311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
