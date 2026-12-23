// Rock needles, their pines and the old bridges between them, far out in the sea of clouds:
// colour from the vertices, streaks of stone from noise, then the air between them and the eye.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_disabled, fog_disabled;

uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 air_color : source_color = vec3(0.66, 0.74, 0.86);
uniform float air_light = 1.0;
// Metres at which half of the colour has gone into the air, and where the clouds lie.
uniform float air_half = 1700.0;
uniform float cloud_level = 24.0;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float streaks = texture(grain, vec2((world.x + world.z) * 0.031, world.y * 0.006)).r;
	float blotch = texture(grain, (world.xz + world.yy) * 0.009).r;
	// Vertex colours are written as seen on screen: the light wants them linear.
	vec3 colour = pow(COLOR.rgb, vec3(2.2)) * (0.66 + 0.5 * streaks + 0.22 * blotch);
	float away = length(world - CAMERA_POSITION_WORLD);
	float air = 1.0 - exp2(-away / air_half);
	// The feet fade into the white of the clouds.
	float foot = 1.0 - smoothstep(cloud_level, cloud_level + 16.0, world.y);
	float gone = max(air, foot * 0.7);
	ALBEDO = colour * (1.0 - gone);
	EMISSION = air_color * gone * air_light;
	ROUGHNESS = 1.0;
	// Where the normals of a sharp fold cancel out the pixel would be NaN, which the bloom
	// turns into a white disc: there the face looks back at the eye. NaN fails the test.
	NORMAL = dot(NORMAL, NORMAL) > 0.5 ? NORMAL : VIEW;
}
