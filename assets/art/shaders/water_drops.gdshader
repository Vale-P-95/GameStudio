// Drops and torn sheets of water thrown up by a foot (WaterSplash). A drop is a little ball that gives
// back the light round its rim; a sheet is a lace that opens into holes and is gone.
shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;

// 0 a drop, 1 a sheet.
uniform float sheet = 0.0;
// Cells with bright walls: the threads of water of a sheet.
uniform sampler2D lace : filter_linear_mipmap, repeat_enable;
uniform vec3 water_color : source_color = vec3(0.86, 0.94, 0.95);

varying float age;
varying float odd;

void vertex() {
	age = INSTANCE_CUSTOM.y;
	odd = INSTANCE_CUSTOM.x;
}

void fragment() {
	vec2 from_middle = UV * 2.0 - 1.0;
	float out_there = length(from_middle);
	float thick;
	if (sheet > 0.5) {
		// Threads gather upward, the holes between them widen as it falls apart.
		float threads = texture(lace, UV * vec2(0.34, 0.2) + vec2(odd * 3.7, odd * 1.9 + age * 0.05)).r;
		float body = smoothstep(1.0, 0.25, out_there + (0.5 - threads) * 0.7);
		thick = smoothstep(0.05 + age * 0.62, 0.6 + age * 0.75, threads + body * 0.35) * body;
		thick *= 0.62 * smoothstep(1.0, 0.45, age);
		NORMAL = normalize(vec3(from_middle * 0.7, 0.6));
	} else {
		if (out_there > 1.0) {
			discard;
		}
		vec3 ball = vec3(from_middle.x, -from_middle.y, sqrt(1.0 - out_there * out_there));
		NORMAL = ball;
		// Clear in the middle, bright round the rim and where the light comes out.
		thick = mix(0.35, 0.95, pow(out_there, 2.5)) * smoothstep(1.0, 0.8, age);
	}
	ALBEDO = water_color;
	BACKLIGHT = water_color * 0.5;
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	// Close to the lens a drop would cover the view.
	ALPHA = thick * smoothstep(0.25, 0.7, -VERTEX.z);
}
