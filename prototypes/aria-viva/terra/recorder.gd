## Writes down all that the living air of the game reads in a frame, so that `ripeti.gd` can do
## the same frame again in a second, with other shaders, without the land.
## A tool of `scatti.gd` (order "registra"), never for the game.
extends "res://src/rendering/living_air/living_air_effect.gd"

const FLAT := """
layout(set = 0, binding = 0) uniform sampler2D from;
layout(set = 0, binding = 1, std430) restrict writeonly buffer To { vec4 to[]; };
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = textureSize(from, 0);
	if (all(lessThan(at, size))) {
		to[at.y * size.x + at.x] = texelFetch(from, at, 0);
	}
}
"""
## One number a texel.
const LONE := """
layout(set = 0, binding = 0) uniform sampler2D from;
layout(set = 0, binding = 1, std430) restrict writeonly buffer To { float to[]; };
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = textureSize(from, 0);
	if (all(lessThan(at, size))) {
		to[at.y * size.x + at.x] = texelFetch(from, at, 0).r;
	}
}
"""
const SOLID := """
layout(set = 0, binding = 0) uniform sampler3D from;
layout(set = 0, binding = 1, std430) restrict writeonly buffer To { vec4 to[]; };
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	ivec3 size = textureSize(from, 0);
	if (all(lessThan(at, size.xy))) {
		for (int z = 0; z < size.z; z++) {
			to[(z * size.y + at.y) * size.x + at.x] = texelFetch(from, ivec3(at, z), 0);
		}
	}
}
"""

## Folder of the next frame to write; empties itself when it is done.
var wanted := ""
var _writers: Dictionary[String, Array] = {}


func _draw(depth: RID, color: RID, screen: Vector2i) -> void:
	if wanted != "":
		DirAccess.make_dir_recursive_absolute(wanted)
		var sizes := {"screen": [screen.x, screen.y], "atlas": _has_atlas(), "fog": _fog_is_on()}
		_write("color", FLAT, color, sizes)
		_write("depth", LONE, depth, sizes)
		if _has_atlas():
			_write("shadow", LONE, _atlas.atlas, sizes)
		_write("clouds", LONE, _clouds.map, sizes)
		var names := ["near_map", "far_map", "near_ground", "far_ground", "wake", "noise_map"]
		var fog := _fog_maps()
		for i in fog.size():
			_write(names[i], SOLID if i == 5 else FLAT, fog[i], sizes)
		var file := FileAccess.open(wanted.path_join("data.bin"), FileAccess.WRITE)
		file.store_buffer(_kit.rd.buffer_get_data(_buffer))
		file = FileAccess.open(wanted.path_join("sizes.json"), FileAccess.WRITE)
		file.store_string(JSON.stringify(sizes))
		wanted = ""
	super(depth, color, screen)


func _write(name: String, body: String, from: RID, sizes: Dictionary) -> void:
	if not _writers.has(body):
		var made := _kit.shader(body)
		_writers[body] = [made, _kit.rd.compute_pipeline_create(made)]
	var form := _kit.rd.texture_get_format(from)
	sizes[name] = [form.width, form.height, form.depth]
	var bytes := form.width * form.height * form.depth * (4 if body == LONE else 16)
	var to := _kit.rd.storage_buffer_create(bytes)
	var parts: Array[RDUniform] = [
		Kit.sampled(0, _sharp, from),
		Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 1, to),
	]
	_kit.run(_writers[body][0], _writers[body][1], parts, Vector2i(form.width, form.height))
	var file := FileAccess.open(wanted.path_join(name + ".bin"), FileAccess.WRITE)
	file.store_buffer(_kit.rd.buffer_get_data(to))
	_kit.rd.free_rid(to)
