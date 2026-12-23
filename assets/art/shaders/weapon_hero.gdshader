// Whole-weapon hero models: their painted 4K texture, plus real metal where the paint is grey.
// The models have no metal mask (everything is painted as matte), so bare, unsaturated pixels
// are read as metal and take the shared scratched steel (assets/art/3d/weapons/surfaces),
// projected from three sides in the model's own space so it never slides or stretches.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D steel_detail : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 colour : source_color = vec3(1.0);
uniform float normal_depth = 1.0;
uniform float tiles = 7.0;
// How grey a pixel must be to count as metal.
uniform float grey_limit : hint_range(0.0, 1.0) = 0.20;
uniform float scratches : hint_range(0.0, 1.0) = 0.5;
uniform float metal : hint_range(0.0, 1.0) = 0.38;
// Metal reflects instead of scattering: lift its paint so it keeps the painted brightness.
uniform float lift : hint_range(0.0, 1.0) = 0.5;

varying vec3 model_point;
varying vec3 model_normal;

void vertex() {
	model_point = VERTEX;
	model_normal = NORMAL;
}

void fragment() {
	vec3 paint = texture(albedo_map, UV).rgb * colour;
	vec3 orm = texture(orm_map, UV).rgb;
	float high = max(paint.r, max(paint.g, paint.b));
	float low = min(paint.r, min(paint.g, paint.b));
	float grey = 1.0 - smoothstep(grey_limit, grey_limit + 0.14, (high - low) / max(high, 0.02));
	// Warm greys are bone, cord and wood: only neutral or cold ones are metal.
	grey *= 1.0 - smoothstep(0.03, 0.09, paint.r - paint.b);
	grey *= smoothstep(0.015, 0.05, high);

	vec3 side = pow(abs(normalize(model_normal)), vec3(4.0));
	side /= side.x + side.y + side.z;
	vec3 p = model_point * tiles;
	vec3 steel = texture(steel_detail, p.zy).rgb * side.x;
	steel += texture(steel_detail, p.xz).rgb * side.y;
	steel += texture(steel_detail, p.xy).rgb * side.z;

	float mark = (steel.r - 0.5) * scratches * grey;
	paint = mix(paint, paint * (1.0 + lift) + 0.035 * lift, grey);
	ALBEDO = paint * (1.0 + mark * 1.6) + vec3(max(mark, 0.0) * 0.12);
	ROUGHNESS = clamp(mix(orm.g, 0.36 + (steel.g - 0.5) * 1.1 + (orm.g - 0.5) * 0.4, grey * 0.8), 0.1, 1.0);
	METALLIC = metal * grey;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	AO = orm.r;
}
