// The light on what stands hundreds of metres away in the sea of clouds (FarSpires): sun and sky
// of the hour, the shade baked in the model, then the air up to the eye. Lit by hand: the engine
// has no shadow and no occlusion that far, and its lighting of thin folds made single pixels NaN.

uniform vec3 air_color : source_color = vec3(0.66, 0.74, 0.86);
uniform float air_light = 1.0;
// The clouds at its foot, in the light of the hour.
uniform vec3 cloud_color : source_color = vec3(0.90, 0.88, 0.86);
uniform vec3 sun_way = vec3(0.4, 0.7, 0.6);
uniform vec3 sun_light : source_color = vec3(1.0, 0.95, 0.85);
uniform vec3 sky_light : source_color = vec3(0.55, 0.62, 0.78);
// Metres at which half of the colour has gone into the air, and where the clouds lie.
uniform float air_half = 2100.0;
uniform float cloud_level = 24.0;

// 0 above the clouds, 1 where they have closed over the rock.
float far_foot(float height) {
	return 1.0 - smoothstep(cloud_level - 2.0, cloud_level + 22.0, height);
}

// True where a pixel of the foot is already cloud: the last metres dissolve in the real sheet
// behind, whose light and shadow no single colour can match, so no edge is left.
bool far_in_cloud(float height, vec2 pixel) {
	float grain = fract(52.9829189 * fract(dot(floor(pixel), vec2(0.06711056, 0.00583715))));
	return smoothstep(0.45, 0.95, far_foot(height)) > grain * 0.99 + 0.005;
}

// `n` in the world, `sky` = share of the sky the point sees, `wrap` softens the edge of the light
// (leaves let it through), `clear` thins the air (0-1).
vec3 far_light(vec3 colour, vec3 n, float sky, vec3 world, vec3 eye, float wrap, float clear) {
	float facing = clamp((dot(n, sun_way) + wrap) / (1.0 + wrap), 0.0, 1.0);
	// A point deep in a cleft does not see the sun either.
	float sunny = facing * smoothstep(0.06, 0.55, sky);
	// The clouds under it send light back up.
	vec3 around = mix(mix(sky_light, sun_light, 0.55) * 0.80, sky_light, n.y * 0.5 + 0.5);
	vec3 lit = colour * (around * (0.16 + 0.95 * sky) + sun_light * sunny * 1.5) * air_light;
	float air = (1.0 - exp2(-length(world - eye) / air_half)) * (1.0 - clear);
	lit = mix(lit, air_color * air_light, clamp(air, 0.0, 1.0));
	return clamp(mix(lit, cloud_color, smoothstep(0.0, 0.9, far_foot(world.y))), vec3(0.0), vec3(1.0));
}
