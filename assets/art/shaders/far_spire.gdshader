// Rock needles, their pines and the old bridges between them, far out in the sea of clouds:
// colour from the vertices, streaks of stone from noise, then the air between them and the eye.
shader_type spatial;
// Lit by hand: the engine's lighting of these folds made single pixels NaN on the GPU, which the
// bloom turned into white discs.
render_mode unshaded, cull_back, fog_disabled;

uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 air_color : source_color = vec3(0.66, 0.74, 0.86);
uniform float air_light = 1.0;
uniform vec3 sun_way = vec3(0.4, 0.7, 0.6);
uniform vec3 sun_light : source_color = vec3(1.0, 0.95, 0.85);
uniform vec3 sky_light : source_color = vec3(0.55, 0.62, 0.78);
// Metres at which half of the colour has gone into the air, and where the clouds lie.
uniform float air_half = 1700.0;
uniform float cloud_level = 24.0;

varying vec3 world;
varying vec3 facing;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// The needles are stretched: the normal goes through the inverse of the stretch.
	facing = transpose(inverse(mat3(MODEL_MATRIX))) * NORMAL;
}

void fragment() {
	float streaks = texture(grain, vec2((world.x + world.z) * 0.031, world.y * 0.006)).r;
	float blotch = texture(grain, (world.xz + world.yy) * 0.009).r;
	// Vertex colours are written as seen on screen: the light wants them linear. At the edge of
	// a thin face they can be carried below zero, where pow is undefined.
	vec3 colour = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	colour *= 0.66 + 0.5 * streaks + 0.22 * blotch;
	float lengthway = length(facing);
	vec3 n = lengthway > 0.0001 ? facing / lengthway : vec3(0.0, 1.0, 0.0);
	vec3 lit = colour * (sky_light + sun_light * max(dot(n, sun_way), 0.0)) * air_light;
	// Alpha below one is the fortress: a warm light of its own and clearer air before it.
	float warm = 1.0 - clamp(COLOR.a, 0.0, 1.0);
	lit += colour * vec3(0.75, 0.62, 0.50) * warm * air_light;
	float away = length(world - CAMERA_POSITION_WORLD);
	float air = (1.0 - exp2(-away / air_half)) * (1.0 - 0.3 * warm);
	// The feet fade into the white of the clouds.
	float foot = 1.0 - smoothstep(cloud_level, cloud_level + 16.0, world.y);
	float gone = clamp(max(air, foot * 0.7), 0.0, 1.0);
	ALBEDO = clamp(mix(lit, air_color * air_light, gone), vec3(0.0), vec3(1.0));
}
