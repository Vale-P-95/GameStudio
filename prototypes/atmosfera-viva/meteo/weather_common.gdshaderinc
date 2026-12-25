// PROTOTYPE - NOT FOR PRODUCTION
// What every shader reads from the weather map: sky, land, shadows and rain all use these,
// so the cloud that is seen is the one that shades and rains.

// Baked by `weather_cloud_bake.glsl`: r cloud thickness, g rain rate, b storm charge.
global uniform sampler2D weather_cloud : filter_linear, repeat_enable;
global uniform sampler2D weather_ground : filter_linear, repeat_enable;
// r soft noise, g round billows, b fine brush noise. Seamless.
global uniform sampler2D weather_noise : filter_linear_mipmap, repeat_enable;
// x map size (m), y weather seconds since the bake, z cloud base (m), w cloud depth (m)
global uniform vec4 weather_map;
// xy wind (m/s), zw metres travelled by the air
global uniform vec4 weather_wind;
// xyz toward the sun, w cloud cover over the camera
global uniform vec4 weather_sun;
// xy ground position of the lightning, z intensity, w seed
global uniform vec4 weather_flash;

// The baked map drifts with the wind between two updates, with a single texture read.
vec4 weather_at(vec2 xz) {
	return textureLod(weather_cloud, (xz - weather_wind.xy * weather_map.y) / weather_map.x, 0.0);
}

// Thickness of the painted cloud over a ground point, 0 none to 1 tower.
float cloud_thickness(vec2 xz) {
	return weather_at(xz).r;
}

float cloud_cover(vec2 xz) {
	return smoothstep(0.02, 0.22, cloud_thickness(xz));
}

// Cover between a point of the air or land and the sun.
float sun_blocked(vec3 world) {
	vec3 sun = weather_sun.xyz;
	float height = weather_map.z + weather_map.w * 0.2 - world.y;
	if (height <= 0.0) {
		return 0.0;
	}
	return cloud_cover(world.xz + sun.xz / max(sun.y, 0.08) * height);
}

// The painted bow: red outside, violet inside, 42 degrees from the point opposite the sun.
vec3 rainbow_colour(vec3 dir) {
	float angle = degrees(acos(clamp(dot(dir, -weather_sun.xyz), -1.0, 1.0)));
	float x = (angle - 39.5) / 3.6;
	vec3 main_bow = vec3(0.0);
	if (x > 0.0 && x < 1.0) {
		vec3 hue = clamp(vec3(
				smoothstep(0.45, 0.75, x) + 0.45 * smoothstep(0.25, 0.0, x),
				smoothstep(0.2, 0.45, x) * smoothstep(0.85, 0.6, x),
				smoothstep(0.55, 0.2, x)), 0.0, 1.0);
		main_bow = hue * sin(x * PI);
	}
	// The faint second bow, colours reversed.
	float y = (angle - 50.0) / 4.0;
	if (y > 0.0 && y < 1.0) {
		main_bow += vec3(smoothstep(0.55, 0.2, y), smoothstep(0.2, 0.5, y) * smoothstep(0.8, 0.5, y),
				smoothstep(0.45, 0.8, y)) * sin(y * PI) * 0.3;
	}
	return main_bow;
}
