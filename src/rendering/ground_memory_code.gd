## Turns the live Terrain3D shader into the two halves of the ground memory: a compute shader that
## paints tiles of ground seen from above, and the same terrain shader reading those tiles instead
## of blending the ground textures again at every pixel. Both come from the plugin's own code, so
## the memory holds exactly what the terrain would have drawn.
class_name GroundMemoryCode
extends RefCounted

const TILE := 128
const MAPS: Array[String] = [
	"_height_maps", "_control_maps", "_color_maps", "_texture_array_albedo", "_texture_array_normal"
]
const FIRST_LIST_BINDING := 8
const END_OF_BLEND := "	vec3 normal_map = fma("
const LAST_LINE_OF_BLEND := "	float weight_inv = 1.0 / max(mat.total_weight, 1e-8);"
const ONE_GROUND := "	bool one_ground = false;\n	if ("
const FIRST_PASS := "	accumulate_material(base_ddx, base_ddy, TNB, one_ground"
const OTHER_PASSES := "if (bilerp && !one_ground) {"

const PAINT_HEAD := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 5, rgba8) uniform restrict writeonly image2DArray kept_colour;
layout(set = 0, binding = 6, rgba8) uniform restrict writeonly image2DArray kept_shape;
layout(push_constant, std430) uniform Tile {
	ivec2 tile;
	int layer;
	int tiles_across;
	float texel;
	float seen_from;
	float crispness;
	float spare;
} order;
#define PI 3.14159265358979
#define TAU 6.28318530717959
#define RENDERER_COMPATIBILITY 0
#define CURRENT_RENDERER 2
#define dFdxCoarse(a) step_x
#define dFdyCoarse(a) step_y
vec3 step_x;
vec3 step_y;
vec3 NORMAL;
vec3 TANGENT;
vec3 BINORMAL;
vec3 VERTEX = vec3(0.0);
vec2 UV;
vec2 UV2;
const mat4 VIEW_MATRIX = mat4(1.0);
"""
const PAINT_TAIL := """
	vec3 bent = normalize(mat.normal_rough.xyz);
	vec3 light = max(mat.albedo_height.rgb, vec3(0.0));
	vec3 stored = mix(1.055 * pow(light, vec3(1.0 / 2.4)) - 0.055, light * 12.92,
			lessThan(light, vec3(0.0031308)));
	ivec2 inside = ivec2(gl_GlobalInvocationID.xy);
	int across = order.tiles_across;
	ivec2 slot = order.tile - across * ivec2(floor(vec2(order.tile) / float(across)));
	ivec3 spot = ivec3(slot * %d + inside, order.layer);
	imageStore(kept_colour, spot, vec4(stored, mat.normal_rough.a));
	imageStore(kept_shape, spot, vec4(bent.xz * 0.5 + 0.5, mat.normal_map_depth * 0.5, mat.ao));
}

void main() {
	vec2 inside = vec2(gl_GlobalInvocationID.xy) + 0.5;
	v_vertex.xz = (vec2(order.tile) * %d.0 + inside) * order.texel;
	UV = v_vertex.xz * _vertex_density;
	UV2 = fma(UV, vec2(_region_texel_size), vec2(0.5 * _region_texel_size));
	float reach = order.texel * _vertex_density;
	v_vertex.y = interpolated_height(UV);
	step_x = vec3(order.texel, interpolated_height(UV + vec2(reach, 0.0)) - v_vertex.y, 0.0);
	step_y = vec3(0.0, interpolated_height(UV + vec2(0.0, reach)) - v_vertex.y, order.texel);
	v_vertex_xz_dist = 0.0;
	v_camera_pos = v_vertex + vec3(0.0, order.seen_from, 0.0);
	step_x *= order.crispness;
	step_y *= order.crispness;
	paint();
}
"""
## One smaller copy of a tile from the one above it.
const FOLD := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0, rgba8) uniform restrict readonly image2DArray big;
layout(set = 0, binding = 1, rgba8) uniform restrict writeonly image2DArray small;
layout(push_constant, std430) uniform Tile {
	ivec2 corner;
	int layer;
	int side;
	int is_colour;
	int spare_0;
	int spare_1;
	int spare_2;
} order;

vec4 opened(vec4 c) {
	vec3 light = mix(pow((c.rgb + 0.055) / 1.055, vec3(2.4)), c.rgb / 12.92,
			lessThan(c.rgb, vec3(0.04045)));
	return order.is_colour == 1 ? vec4(light, c.a) : c;
}

vec4 closed(vec4 c) {
	vec3 stored = mix(1.055 * pow(c.rgb, vec3(1.0 / 2.4)) - 0.055, c.rgb * 12.92,
			lessThan(c.rgb, vec3(0.0031308)));
	return order.is_colour == 1 ? vec4(stored, c.a) : c;
}

void main() {
	ivec2 inside = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(inside, ivec2(order.side)))) {
		return;
	}
	ivec2 to = order.corner + inside;
	vec4 sum = opened(imageLoad(big, ivec3(to * 2, order.layer)));
	sum += opened(imageLoad(big, ivec3(to * 2 + ivec2(1, 0), order.layer)));
	sum += opened(imageLoad(big, ivec3(to * 2 + ivec2(0, 1), order.layer)));
	sum += opened(imageLoad(big, ivec3(to * 2 + ivec2(1, 1), order.layer)));
	imageStore(small, ivec3(to, order.layer), closed(sum * 0.25));
}
"""
## The terrain writes this list in a way only the shading language of Godot takes.
const EMPTY_WEIGHTS := "t_weights = vec2[4](vec2(0), vec2(0), vec2(0), vec2(0));"
## `ground_memory_rings` holds, for every ring, the metres that are painted and can be read.
const READ_HEAD := """
uniform highp sampler2DArray ground_memory_colour
	: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform highp sampler2DArray ground_memory_shape : filter_linear_mipmap_anisotropic, repeat_enable;
uniform highp vec4 ground_memory_rings[RINGS];
uniform float ground_memory_ao_affect = 0.0;
uniform float ground_memory_crispness = 1.0;
const float GROUND_MEMORY_SPAN[RINGS] = SPANS;
const ivec2 GROUND_MEMORY_LAYER[RINGS] = LAYERS;
const float GROUND_MEMORY_FAR_SPAN = FAR_WIDE;

int ground_memory_ring(vec2 spot) {
	for (int i = 0; i < RINGS; i++) {
		if (all(greaterThan(spot, ground_memory_rings[i].xy))
				&& all(lessThan(spot, ground_memory_rings[i].zw))) {
			return i;
		}
	}
	return -1;
}

void recall_ground(int ring, vec2 spot, vec2 along_x, vec2 along_y, float far,
		out vec4 colour, out vec4 shape) {
	ivec2 layer = GROUND_MEMORY_LAYER[ring];
	along_x *= ground_memory_crispness;
	along_y *= ground_memory_crispness;
	bool two = layer.x != layer.y;
	colour = vec4(0.0);
	shape = vec4(0.0);
	if (!two || far < 1.0) {
		float shrink = 1.0 / GROUND_MEMORY_SPAN[ring];
		vec3 here = vec3(spot * shrink, float(layer.x));
		colour = textureGrad(ground_memory_colour, here, along_x * shrink, along_y * shrink);
		shape = textureGrad(ground_memory_shape, here, along_x * shrink, along_y * shrink);
	}
	if (two && far > 0.0) {
		float shrink = 1.0 / GROUND_MEMORY_FAR_SPAN;
		vec3 there = vec3(spot * shrink, float(layer.y));
		colour = mix(colour, textureGrad(ground_memory_colour, there,
				along_x * shrink, along_y * shrink), far);
		shape = mix(shape, textureGrad(ground_memory_shape, there,
				along_x * shrink, along_y * shrink), far);
	}
}
"""
const READ_TEST := """	int kept_ring = -1;
	float seen_from = length(v_vertex - v_camera_pos);
	if (bilerp && seen_from > KEPT_FROM && min(min(index_normal[0].y, index_normal[1].y),
			min(index_normal[2].y, index_normal[3].y)) > 0.84) {
		kept_ring = ground_memory_ring(v_vertex.xz);
	}
	bool kept = kept_ring >= 0;
	bool one_ground = false;
	if (!kept && """
const READ_KEPT := """	if (kept) {
		vec4 kept_colour;
		vec4 kept_shape;
		recall_ground(kept_ring, v_vertex.xz, base_ddx.xz, base_ddy.xz,
				smoothstep(dual_scale_near, dual_scale_far, seen_from), kept_colour, kept_shape);
		vec2 bent = kept_shape.xy * 2.0 - 1.0;
		float upright = sqrt(max(1.0 - dot(bent, bent), 0.0));
		mat.albedo_height = vec4(kept_colour.rgb, 0.0);
		mat.normal_rough = vec4(bent.x, upright, bent.y, kept_colour.a);
		mat.normal_map_depth = kept_shape.z * 2.0;
		mat.ao = kept_shape.w;
		mat.ao_affect = ground_memory_ao_affect;
		mat.total_weight = 1.0;
	}
"""


## True when the terrain shader still has every line this file works on.
static func fits(code: String) -> bool:
	for needed: String in [
		END_OF_BLEND,
		LAST_LINE_OF_BLEND,
		ONE_GROUND,
		FIRST_PASS,
		OTHER_PASSES,
		"void vertex() {",
		"void fragment() {",
		"dual_scale_far"
	]:
		if not code.contains(needed):
			return false
	return true


## The compute shader that paints one tile. `value_of` gives the value of a uniform by name; the
## lists among them are not written in the code but returned in `lists`, in binding order.
static func painter(code: String, value_of: Callable, lists: Array[String]) -> String:
	var vertex_from := code.find("void vertex() {")
	var fragment_from := code.find("void fragment() {")
	var helpers := code.substr(0, vertex_from)
	var after_vertex := code.find("\n}", vertex_from) + 2
	helpers += code.substr(after_vertex, fragment_from - after_vertex)
	var body := code.substr(fragment_from, code.find(END_OF_BLEND) - fragment_from)
	body = body.replace("void fragment() {", "void paint() {")
	body = body.replace("t_weights = {vec2(0), vec2(0), vec2(0), vec2(0)};", EMPTY_WEIGHTS)
	var out := PAINT_HEAD + _declarations(helpers, value_of, lists)
	return out + body + PAINT_TAIL % [TILE, TILE]


## The terrain shader that reads the memory from `kept_from` metres on. `spans` are the widths
## of the rings in metres, `layers` where each ring keeps the near and the far look of the ground,
## `far_span` the width of the ring that holds the far look for all.
static func reader(
	code: String,
	spans: PackedFloat32Array,
	layers: Array[Vector2i],
	far_span: float,
	kept_from: float
) -> String:
	var span_words := PackedStringArray()
	var layer_words := PackedStringArray()
	for i in spans.size():
		span_words.append("%.4f" % spans[i])
		layer_words.append("ivec2(%d, %d)" % [layers[i].x, layers[i].y])
	var head := READ_HEAD.replace("= SPANS", "= {%s}" % ", ".join(span_words))
	head = head.replace("= LAYERS", "= {%s}" % ", ".join(layer_words))
	head = head.replace("FAR_WIDE", "%.4f" % far_span)
	head = head.replace("RINGS", str(spans.size()))
	code = code.replace("void fragment() {", head + "\nvoid fragment() {")
	code = code.replace(ONE_GROUND, READ_TEST.replace("KEPT_FROM", "%.3f" % kept_from))
	code = code.replace(FIRST_PASS, "	if (!kept) " + FIRST_PASS.strip_edges())
	code = code.replace(OTHER_PASSES, "if (bilerp && !one_ground && !kept) {")
	return code.replace(LAST_LINE_OF_BLEND, READ_KEPT + LAST_LINE_OF_BLEND)


static func _declarations(helpers: String, value_of: Callable, lists: Array[String]) -> String:
	var uniform := (
		RegEx
		. create_from_string(
			"^uniform\\s+(?:highp\\s+|mediump\\s+|lowp\\s+)?(\\w+)\\s+(\\w+)\\s*(?:\\[\\s*(\\w+)\\s*\\])?"
		)
	)
	var out := PackedStringArray()
	for line in helpers.split("\n"):
		var bare := line.strip_edges()
		if (
			bare.begins_with("shader_type")
			or bare.begins_with("render_mode")
			or bare.begins_with("group_uniforms")
			or bare.begins_with("#include")
		):
			continue
		if bare.begins_with("varying "):
			out.append(bare.trim_prefix("varying ").trim_prefix("flat "))
			continue
		var found := uniform.search(bare)
		if found == null:
			out.append(line)
			continue
		var type := found.get_string(1)
		var name := found.get_string(2)
		if type.begins_with("sampler"):
			if MAPS.has(name):
				var place := MAPS.find(name)
				out.append("layout(set = 0, binding = %d) uniform %s %s;" % [place, type, name])
		elif found.get_string(3) != "":
			(
				out
				. append(
					(
						"layout(set = 0, binding = %d, std430) restrict readonly buffer B%s { %s %s[]; };"
						% [FIRST_LIST_BINDING + lists.size(), name, type, name]
					)
				)
			)
			lists.append(name)
		else:
			out.append("const %s %s = %s;" % [type, name, _written(type, value_of.call(name))])
	return "\n".join(out)


static func _written(type: String, value: Variant) -> String:
	match type:
		"bool":
			return "true" if value else "false"
		"int":
			return str(int(value)) if value != null else "0"
		"uint":
			return "%du" % (int(value) & 0xFFFFFFFF) if value != null else "0u"
		"float":
			return "float(%.9f)" % float(value) if value != null else "0.0"
	if value is Color:
		value = value.srgb_to_linear()
	var size := int(type.right(1))
	var parts := PackedStringArray()
	for i in size:
		parts.append("%.9f" % (float(value[i]) if value != null else 0.0))
	return "%s(%s)" % [type, ", ".join(parts)]
