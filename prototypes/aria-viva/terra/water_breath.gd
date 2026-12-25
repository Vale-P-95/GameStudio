# PROTOTYPE - NOT FOR PRODUCTION
## The mist that a marsh or a sea breathes out: cold wet air is born over the water, cell by cell,
## on top of HeavyAir (`../flusso/`), that then makes it run, curl and spill over the banks. By
## itself HeavyAir cools all the ground alike. One small pass on 256 x 256 cells for each level,
## once every `every_s` seconds. It leans on private parts of HeavyAir.
extends RefCounted

const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rg32f, set = 0, binding = 0) uniform restrict image2D layer;  // thickness (m), water (g/m2)
layout(set = 0, binding = 1) uniform sampler2D marks;  // blue = water
layout(push_constant, std430) uniform Push {
	vec4 window;  // corner x, z, side, side of a cell, of the map of the marks
	ivec2 origin;
	float cell;
	float share;  // how much of what is missing is born now
	vec4 full;  // thickness over water and over land (m), water of each metre (g/m3), size of patches
} push;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float patches(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f *= f * (3.0 - 2.0 * f);
	float a = mix(hash(i), hash(i + vec2(1, 0)), f.x);
	return mix(a, mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void main() {
	ivec2 texel = ivec2(gl_GlobalInvocationID.xy);
	ivec2 cell = push.origin + ((texel - push.origin) & 255);
	vec2 at = (vec2(cell) + 0.5) * push.cell;
	float water = textureLod(marks, (at - push.window.xy) / push.window.z, 0.0).b;
	// Water does not steam alike everywhere: banks with clear water between them.
	float uneven = 0.65 * patches(at / push.full.w) + 0.35 * patches(at / push.full.w * 2.7 + 9.0);
	uneven = smoothstep(0.28, 0.72, uneven);
	float goal = mix(push.full.y, push.full.x * mix(0.25, 1.25, uneven), water);
	vec2 now = imageLoad(layer, texel).xy;
	now.x += max(goal - now.x, 0.0) * push.share;
	now.y += max(goal * push.full.z - now.y, 0.0) * push.share;
	imageStore(layer, texel, vec4(now, 0.0, 0.0));
}
"""

var _rd: RenderingDevice
var _shader: RID
var _pipe: RID
var _sampler: RID
var _spec: Dictionary = {}
var _wait := 0.0


## `spec` is the block "water" of "flow" in the file of the land. False if it does not compile.
func setup(rd: RenderingDevice, spec: Dictionary) -> bool:
	_rd = rd
	_spec = spec
	var source := RDShaderSource.new()
	source.source_compute = CODE
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error("WaterBreath: " + spirv.compile_error_compute)
		return false
	_shader = rd.shader_create_from_spirv(spirv)
	_pipe = rd.compute_pipeline_create(_shader)
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_sampler = rd.sampler_create(state)
	return true


func renumber(spec: Dictionary) -> void:
	_spec = spec


## One frame: now and then a little mist is born. `amount` is how much this hour should have.
func drive(air: RefCounted, ground: Node, delta: float, amount: float) -> void:
	_wait += delta
	if _wait < float(_spec["every_s"]):
		return
	blow(air, ground, amount, 1.0 - exp(-_wait / float(_spec["born_in_s"])))
	_wait = 0.0


## Brings the layer toward the full one by `share`; 1 lays it whole at once.
func blow(air: RefCounted, ground: Node, amount: float, share: float) -> void:
	if amount <= 0.0:
		return
	RenderingServer.call_on_render_thread(_blow.bind(air, ground, amount, share))


func release() -> void:
	for rid in [_pipe, _shader, _sampler]:
		if rid.is_valid():
			_rd.free_rid(rid)
	_pipe = RID()


func _blow(air: RefCounted, ground: Node, amount: float, share: float) -> void:
	if not _pipe.is_valid():
		return
	var cells: Array = air.get_script().get_script_constant_map()["CELL"]
	for level in 2:
		var grid: Object = (air.get("_levels") as Array)[level]
		var marks: Texture2D = ground.get("far_marks" if level == 1 else "near_marks")
		var window: Vector4 = ground.call("window", level == 1)
		var push := PackedByteArray()
		push.resize(48)
		for i in 4:
			push.encode_float(i * 4, window[i])
		var origin: Vector2i = grid.get("origin")
		push.encode_s32(16, origin.x)
		push.encode_s32(20, origin.y)
		push.encode_float(24, float(cells[level]))
		push.encode_float(28, share)
		push.encode_float(32, float(_spec["over_water_m"]) * amount)
		push.encode_float(36, float(_spec["over_land_m"]) * amount)
		push.encode_float(40, float(_spec["grams"]))
		push.encode_float(44, float(_spec["patch_m"]))
		var layer := RDUniform.new()
		layer.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		layer.binding = 0
		layer.add_id((grid.get("layer") as Array)[int(grid.get("now"))])
		var map := RDUniform.new()
		map.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		map.binding = 1
		map.add_id(_sampler)
		map.add_id(ground.call("device_texture", marks))
		var parts: Array[RDUniform] = [layer, map]
		var list := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(list, _pipe)
		_rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(_shader, 0, parts), 0)
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, 32, 32, 1)
		_rd.compute_list_end()
