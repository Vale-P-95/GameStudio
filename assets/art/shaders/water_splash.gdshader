// Water thrown up by whoever steps, runs or falls into it, for WaterSplash
// (src/vfx/water_splash.gd): one card per particle, stretched along its flight. Most carry a
// spray of small beads that spread as they fly; every fifth one is a sheet of water that tears
// into shreds.
// Cost per fragment: one noise read.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform sampler2D flow_noise : filter_linear, repeat_enable;

varying flat float v_life;
varying flat float v_seed;
varying flat float v_sheet;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = fract(float(INSTANCE_ID) * 0.6180339);
	v_sheet = INSTANCE_ID % 5 == 0 ? 1.0 : 0.0;
	// Both open as they fly: the spray keeps its beads small, the sheet only stretches.
	VERTEX.xy *= mix(vec2(0.8, 1.0) + v_life * 1.2, vec2(0.7, 1.0) + v_life * 0.5, v_sheet);
}

vec3 scatter(vec2 cell) {
	vec3 p = fract(vec3(cell.xyx + v_seed * 91.7) * vec3(0.1031, 0.103, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yzz) * p.zyx);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float n = texture(flow_noise, UV * vec2(0.9, 0.45) + vec2(v_seed * 3.1, v_seed * 7.3)).r;
	float alpha;
	vec3 normal;
	if (v_sheet > 0.5) {
		// Broken water: holes open in it until only shreds are left.
		float body = 1.0 - dot(p, p);
		float torn = body * 0.7 + (n - 0.5) * 3.4 - v_life * 2.6 + 0.25;
		alpha = smoothstep(0.0, 0.4, torn) * smoothstep(0.0, 0.5, body) * 0.34;
		normal = vec3(p.x * 0.6 + (n - 0.5) * 1.6, 0.35 + (0.5 - n), 0.7);
	} else {
		// Five beads across, each in its own cell, fewer and smaller towards the rim.
		vec2 grid = UV * vec2(5.0, 4.0);
		vec3 dice = scatter(floor(grid));
		float size = mix(0.08, 0.27, dice.z * dice.z) * (1.0 - v_life * 0.45);
		vec2 d = (fract(grid) - mix(vec2(0.35), vec2(0.65), dice.xy)) / size;
		d.y *= 0.62;
		float body = 1.0 - dot(d, d);
		vec2 home = (floor(grid) + 0.5) / vec2(5.0, 4.0) - 0.5;
		float kept = step(length(home) * 1.7, dice.x);
		alpha = smoothstep(0.0, 0.6, body) * kept * 0.65;
		normal = vec3(d.x, -d.y, sqrt(max(body, 0.02)));
	}
	alpha *= 1.0 - smoothstep(0.7, 1.0, v_life);
	if (alpha < 0.01) {
		discard;
	}
	NORMAL = normalize(normal);
	// Mostly clear: what shows is the light it bends, never a white paint.
	ALBEDO = vec3(0.4, 0.46, 0.47);
	ALPHA = alpha;
	ROUGHNESS = 0.18;
	SPECULAR = 0.5;
	// Water passes on the light behind it.
	BACKLIGHT = vec3(0.2, 0.23, 0.24);
}
