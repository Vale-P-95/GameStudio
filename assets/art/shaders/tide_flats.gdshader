// Wet sand, tide pools and rivulets on the flats left by the ebb (Narrows, concept 09).
// Everything comes from world position and height, so the UVs only tell how far the paving is.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, specular_disabled, diffuse_lambert;

// four unrelated noises, one per channel: one fetch serves several uses
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
// bedrock bared by the waves: painted ground, height of the paint in the alpha
uniform sampler2D shelf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D shelf_bump : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float shelf_metres = 5.0;
uniform vec3 salt_color : source_color = vec3(0.93, 0.90, 0.84);
uniform float sea = 10.0;
uniform vec3 wet_color : source_color = vec3(0.40, 0.31, 0.27);
uniform vec3 damp_color : source_color = vec3(0.66, 0.53, 0.44);
uniform vec3 pool_shallow : source_color = vec3(0.38, 0.77, 0.75);
uniform vec3 pool_deep : source_color = vec3(0.07, 0.41, 0.54);
// still water gives back the sky when seen low
uniform vec3 sky_color : source_color = vec3(0.50, 0.82, 0.93);
uniform vec3 foam_color : source_color = vec3(0.93, 0.95, 0.90);
// beyond these distances from the camera the skin thins out and is gone (m)
uniform float fade_from = 95.0;
uniform float fade_to = 135.0;

varying vec3 world;
varying float tilt;

void vertex() {
	tilt = length(NORMAL.xz);
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = world.xz;
	float up = world.y - sea;
	float fade = smoothstep(-0.10, 0.0, up) * (1.0 - smoothstep(0.85, 1.10, up))
			* (1.0 - smoothstep(fade_from, fade_to, length(VERTEX)));
	// before any texture or light: most of the far ground ends here
	if (fade < 0.01) {
		discard;
	}
	vec2 warp = texture(noise, at * 0.021).rg - 0.5;
	vec2 bent = at + warp * 7.0;
	float broad = texture(noise, bent * 0.009).b;
	vec4 near = texture(noise, bent * 0.031);
	float small = near.r;
	float grain = texture(noise, at * 0.23).a;

	// low ground holds water: the field crosses its threshold more often near the sea
	float low = 1.0 - smoothstep(0.30, 0.80, up);
	float field = broad * 0.45 + small * 0.55 + low * 0.10 - 0.645 + (grain - 0.5) * 0.05;
	// many small round pools between the large ones
	float dots = texture(noise, bent * 0.085).g + low * 0.06 - 0.74;
	field = max(field, dots * 0.8);
	// no water rests on a bank that falls away: the pools draw back from it in curves
	field -= smoothstep(0.08, 0.42, tilt) * 0.34;
	// nor do they run straight into paving and dry flats: they end before, in curves (UV.x: 0 there)
	float open_ground = smoothstep(0.0, 0.8, UV.x + (small - 0.5) * 0.5 * (1.0 - UV.x));
	field -= (1.0 - open_ground) * 0.40;
	fade *= smoothstep(0.0, 0.30, UV.x);
	// not from the derivatives, which draw a hatching on the steps of the noise texture
	float soft = 0.012 + length(VERTEX) * 0.0005;
	float holds = smoothstep(0.02, 0.10, up) * low;

	// rivulets: thin winding lines where a stretched noise crosses its middle value
	float run = abs(texture(noise, vec2(bent.x * 0.012, bent.y * 0.034) + warp * 0.12).b - 0.52);
	float stream = (1.0 - smoothstep(0.003, 0.010, run)) * smoothstep(0.45, 0.62, near.a) * holds * open_ground;

	float open_water = smoothstep(0.05, 0.3, holds);
	float pool = max(smoothstep(-soft, soft, field) * open_water, stream * 0.8);
	float ring = smoothstep(-0.075, -0.004, field) * (1.0 - pool) * open_water;
	float froth = texture(noise, at * 0.11 + vec2(TIME * 0.006, 0.0)).r;
	float foam = (1.0 - smoothstep(0.001, 0.008, abs(field))) * smoothstep(0.1, 0.5, holds)
			* smoothstep(0.50, 0.70, froth);
	float wet = max(ring, 1.0 - smoothstep(0.08, 0.42, up + (broad - 0.5) * 0.5));
	float damp = smoothstep(0.44, 0.66, near.b) * (1.0 - wet);
	// ripple marks the water combed into the sand
	float comb = smoothstep(0.55, 1.0, sin(bent.x * 5.2 + warp.y * 26.0)) * smoothstep(0.45, 0.65, small) * (1.0 - pool);

	// shelves of bedrock where the swell carries the sand away, none over the line of high water
	float scour = texture(noise, bent * 0.0065 + 0.37).g + (small - 0.5) * 0.16;
	scour -= smoothstep(0.22, 0.62, up) * 0.35;
	vec4 stone = vec4(0.0);
	float bare = 0.0;
	if (scour > 0.50) {
		stone = texture(shelf, at / shelf_metres);
		// the tops of the rock come out of the sand first
		bare = smoothstep(0.0, 0.05, scour - 0.60 + (stone.a - 0.5) * 0.12) * (1.0 - pool);
	}
	// sea water that dried on the rim of the highest pools
	float salt = ring * smoothstep(0.42, 0.65, up) * smoothstep(0.35, 0.60, grain + small * 0.4);
	salt *= 1.0 - smoothstep(0.50, 0.58, scour);  // none on the bedrock, which stays wet

	float cover = max(max(wet * 0.32, damp * 0.18), comb * 0.20);
	float depth = smoothstep(0.0, 0.11, field);
	// clear at the rim, where the sand shows through, fuller in the middle
	float alpha = max(max(cover, pool * (0.74 + depth * 0.22)), foam * 0.55);
	alpha = max(max(alpha, salt * 0.75), bare * 0.97) * fade;
	if (alpha < 0.02) {
		discard;
	}

	vec3 sand = mix(damp_color, wet_color, wet);
	sand *= 1.0 - comb * 0.16 + (grain - 0.5) * 0.22;
	vec3 water = mix(pool_shallow, pool_deep, depth) * (0.90 + grain * 0.20);
	float glint = 0.0;
	vec3 up_normal = vec3(0.0, 1.0, 0.0);
	if (pool > 0.01) {
		vec4 a = texture(noise, at * 0.19 + TIME * vec2(0.011, 0.004));
		vec4 b = texture(noise, at * 0.83 - TIME * vec2(0.014, 0.021));
		// cloud light lying on still water, and the sand seen through it
		water = mix(water, foam_color, smoothstep(0.60, 0.80, a.g) * 0.16);
		water = mix(water, sand, (1.0 - depth) * smoothstep(0.45, 0.75, a.a) * 0.3);
		up_normal = normalize(vec3((a.r - 0.5) * 0.22, 1.0, (a.b - 0.5) * 0.22));
		// glitter on the pools, the same sparkle the sea throws
		glint = smoothstep(0.58, 0.66, b.r * a.r * 1.0 + (b.g - 0.5) * 0.3) * pool;
	}

	vec3 color = mix(mix(sand, salt_color, salt), water, pool);
	if (bare > 0.0) {
		color = mix(color, stone.rgb, bare);
		vec3 bump = texture(shelf_bump, at / shelf_metres).xyz * 2.0 - 1.0;
		up_normal = normalize(mix(up_normal, vec3(bump.x, bump.z, -bump.y), bare));
	}
	color = mix(color, foam_color, foam * 0.6);

	// water, not paint: the sky lies on it at a low angle and the bank darkens its rim
	float mirror = pow(1.0 - clamp(dot(normalize((VIEW_MATRIX * vec4(up_normal, 0.0)).xyz), VIEW), 0.0, 1.0), 4.0);
	color = mix(color, sky_color, pool * mirror * smoothstep(0.42, 0.62, broad + small - 0.5) * 0.75);
	float lip = smoothstep(-soft, soft, field) * (1.0 - smoothstep(0.008, 0.028, field)) * open_water;
	color = mix(color, wet_color * 0.75, lip * 0.65);
	alpha = max(alpha, lip * 0.7 * fade);

	ALBEDO = color;
	ALPHA = alpha;
	ROUGHNESS = mix(mix(0.85, 0.35, max(wet, bare)), 0.22, pool);
	NORMAL = normalize((VIEW_MATRIX * vec4(up_normal, 0.0)).xyz);
	EMISSION = foam_color * glint * fade * 0.8;
}
