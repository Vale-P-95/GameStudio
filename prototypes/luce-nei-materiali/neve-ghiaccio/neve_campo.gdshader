// PROTOTYPE - NOT FOR PRODUCTION
// Snow on the ground, as a height field: the light of the sun is followed through the drift.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://inside.gdshaderinc"
#include "res://neve_luce.gdshaderinc"

uniform sampler2D snow_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D snow_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 tint = vec3(0.80, 0.90, 1.10);
uniform float metres = 9.0;
// Heights in metres with mipmaps; the field is `field_size` metres wide, centred on the origin.
uniform sampler2D heights : filter_linear_mipmap, repeat_disable;
uniform float field_size = 8.0;
uniform float field_texel = 0.015625;

const int STEPS = 8;
// Length of ray followed inside the snow (m): past it nothing comes through anyway.
const float REACH = 0.9;
const float MARCH_FAR = 45.0;

varying vec3 at;

float height_at(vec2 spot, float level) {
	return textureLod(heights, spot / field_size + 0.5, level).r;
}

// Snow between `from` and the sun. x: metres of snow, y: how far the last snow is.
vec2 snow_ahead(vec3 from, vec3 way) {
	vec2 found = vec2(0.0);
	float before = 0.0;
	for (int i = 0; i < STEPS; i++) {
		// Steps grow with the distance: thin lips need centimetres, thick banks do not.
		float share = float(i + 1) / float(STEPS);
		float now = REACH * share * share;
		float middle = 0.5 * (before + now);
		vec3 p = from + way * middle;
		float over = height_at(p.xz, clamp(log2((now - before) / field_texel) - 1.0, 0.0, 4.0)) - p.y;
		float cover = smoothstep(0.0, 0.012 + 0.30 * (now - before), over);
		found.x += cover * (now - before);
		found.y = mix(found.y, now, step(0.02, cover));
		before = now;
	}
	return found;
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 plain = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 share = plain * plain;
	vec3 p = at / metres;
	vec3 paint = texture(snow_albedo, p.xz).rgb * share.y + texture(snow_albedo, p.xy).rgb * share.z
			+ texture(snow_albedo, p.zy).rgb * share.x;
	ALBEDO = clamp(paint * tint, vec3(0.0), vec3(0.95));
	vec2 bend = texture(snow_normal, p.xz).rg * 2.0 - 1.0;
	vec3 normal = normalize(plain + vec3(bend.x, 0.0, bend.y) * 0.8 * share.y);
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);
	vec3 eye = normalize(CAMERA_POSITION_WORLD - at);
	float away = distance(CAMERA_POSITION_WORLD, at);

	// The body of the snow has the mean colour of the paint: the grain of the picture is on top.
	vec3 endless = clamp(textureLod(snow_albedo, vec2(0.5), 12.0).rgb * tint, vec3(0.02), vec3(0.93));
	vec3 fall = fall_of(endless, turn_back);

	// How open the place is: two rings of the height field, a print and a hole.
	float here = at.y;
	float open = pit_open(height_at(at.xz, 3.5) - here, 0.09);
	open = min(open, pit_open((height_at(at.xz, 5.0) - here), 0.27));
	hollow_tone = hollow(endless, open);
	// A steep side sees less sky and more snow.
	hollow_tone *= mix(endless * 0.75, vec3(1.0), plain.y * 0.5 + 0.5);
	IRRADIANCE = vec4(sky_light * hollow_tone, 1.0);

	float facing = dot(plain, to_sun);
	// A slope that turns its back to the sun is under its own drift, whatever lies further on.
	bool back_side = facing < 0.0;
	vec2 ahead = vec2(0.0);
	if (away < MARCH_FAR && to_sun.y > 0.0) {
		ahead = snow_ahead(at + plain * (back_side ? -0.004 : 0.012), to_sun);
	}
	// Two shades of the snow on itself: the back of its own drift, and a rim across the air.
	own_sun = 1.0 - smoothstep(0.0, 0.06, ahead.x);
	own_sun *= smoothstep(-0.12, 0.0, facing);
	// A chord of a round drift makes the same angle at both ends: the light that enters over
	// there is measured by the angle here. From a drift across the air only a part arrives.
	float enters = back_side ? max(-facing, 0.0) * 0.85 + 0.15 : 0.35 * max(to_sun.y, 0.0);
	crossed = slab_through(endless, fall, ahead.x) * enters * (1.0 - own_sun);
	sun_bounce = hollow_bounce(endless, open) * max(to_sun.y, 0.0) * (1.0 - own_sun);
	// Ask for the shadow at the far end of the snow, only where the march is sure of it: at the
	// edge of a shade the shadow map keeps the last word, or a bright line would show.
	float leap = back_side ? ahead.y + 0.04 : (own_sun <= 0.0 ? ahead.y : 0.0);
	LIGHT_VERTEX = VERTEX + (VIEW_MATRIX * vec4(to_sun * leap, 0.0)).xyz;

	// What has crossed little snow still goes the way of the sun.
	crossed *= mix(1.0, min(snow_onward(-dot(to_sun, eye), 0.5), 1.6), onward_amount);
	onwards = mix(1.0, min(snow_onward(-dot(to_sun, eye), clamp(facing, 0.0, 1.0)), 1.9), onward_amount);
	sparkle = glint_field(at, normal, eye, away);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
