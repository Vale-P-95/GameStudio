# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Makes the test textures: computes the stone one tile at a time on a private RenderingDevice, builds the
## smaller levels as it goes and writes BC7 and BC5 chains to disk. Never holds a whole level.
## Example: `BakeSource.new().run(16384, 1, "/tmp/vt/data/wall")` -> wall.bc7 and wall.bc5

const VtBlockChain := preload("res://vt_block_chain.gd")
const SOURCE := "res://bake/procedural_wall.glsl.txt"

var tile := 1024
var _rd: RenderingDevice
var _shaders: Array[RID] = []
var _pipelines: Array[RID] = []
var _buffers: Array[RID] = []  # One tile per level.
var _output: RID
var _owned: Array[RID] = []
var _files: Array[FileAccess] = []
var _size: int
var _levels: int
var _seed: int


## Writes levels down to 4 x 4 texels.
func run(size: int, seed_: int, path: String) -> void:
	_size = size
	_seed = seed_
	tile = mini(tile, size)
	_rd = RenderingServer.create_local_rendering_device()
	_levels = roundi(log(size / 4.0) / log(2.0)) + 1
	for mode in 3:
		var code := RDShaderSource.new()
		code.source_compute = (
			"#version 450\n#define MODE %d\n" % mode + FileAccess.get_file_as_string(SOURCE)
		)
		var compiled := _rd.shader_compile_spirv_from_source(code)
		assert(compiled.compile_error_compute == "", compiled.compile_error_compute)
		_shaders.append(_own(_rd.shader_create_from_spirv(compiled)))
		_pipelines.append(_own(_rd.compute_pipeline_create(_shaders[mode])))
	for level in _levels:
		var side := mini(tile, size >> level)
		_buffers.append(_own(_rd.storage_buffer_create(side * side * 12)))
	_output = _own(_rd.storage_buffer_create(tile * tile * 2))
	for extension: String in ["bc7", "bc5"]:
		_files.append(FileAccess.open("%s.%s" % [path, extension], FileAccess.WRITE))
	var per_side := size / tile
	for index in per_side * per_side:
		var place := _morton(index)
		_dispatch(0, _buffers[0], _buffers[0], place * tile, tile, Vector2i.ZERO, 0)
		_finish_tile(0, place)
		var level := 0
		# Four finished tiles make one tile of the next level.
		while (index + 1) % (1 << (2 * (level + 1))) == 0 and (size >> level) > tile:
			level += 1
			_finish_tile(level, Vector2i(place.x >> level, place.y >> level))
	for level in range(1, _levels):
		if size >> level < tile:
			_finish_tile(level, Vector2i.ZERO)
	_files.clear()
	_pipelines.reverse()
	for rid in _pipelines + _shaders + _buffers + [_output]:
		_rd.free_rid(rid)
	_rd.free()


func _own(rid: RID) -> RID:
	_owned.append(rid)
	return rid


## Encodes the tile of this level, saves it and adds its half-size copy to the next level.
func _finish_tile(level: int, place: Vector2i) -> void:
	var side := mini(tile, _size >> level)
	_dispatch(2, _buffers[level], _output, Vector2i.ZERO, side, Vector2i.ZERO, 0)
	var blocks := side / 4
	var map_bytes := blocks * blocks * 16
	var bytes := _rd.buffer_get_data(_output, 0, map_bytes * 2)
	var level_blocks := (_size >> level) / 4
	var start := VtBlockChain.level_start(_size, level)
	for map in 2:
		for row in blocks:
			_files[map].seek(start + ((place.y * blocks + row) * level_blocks + place.x * blocks) * 16)
			var from := map * map_bytes + row * blocks * 16
			_files[map].store_buffer(bytes.slice(from, from + blocks * 16))
	if level + 1 >= _levels:
		return
	var next_side := mini(tile, _size >> (level + 1))
	var quadrant := Vector2i(place.x & 1, place.y & 1) if next_side == tile else Vector2i.ZERO
	_dispatch(1, _buffers[level], _buffers[level + 1], Vector2i.ZERO, side, quadrant, next_side)


func _dispatch(
	mode: int, from: RID, to: RID, origin: Vector2i, side: int, quadrant: Vector2i, target_side: int
) -> void:
	var uniforms: Array[RDUniform] = []
	var spare := _output if from == to else from
	for buffer: RID in [spare, to]:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
		uniform.binding = uniforms.size()
		uniform.add_id(buffer)
		uniforms.append(uniform)
	var uniform_set := _rd.uniform_set_create(uniforms, _shaders[mode], 0)
	var push := PackedInt32Array(
		[origin.x, origin.y, _size, side, quadrant.x, quadrant.y, target_side, _seed]
	).to_byte_array()
	var groups := side
	if mode == 1:
		groups = side / 2
	elif mode == 2:
		groups = side / 4
	groups = ceili(groups / 8.0)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[mode])
	_rd.compute_list_bind_uniform_set(list, uniform_set, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, groups, groups, 1)
	_rd.compute_list_end()
	_rd.submit()
	_rd.sync()
	_rd.free_rid(uniform_set)


static func _morton(index: int) -> Vector2i:
	var place := Vector2i.ZERO
	for bit in 12:
		place.x |= ((index >> (2 * bit)) & 1) << bit
		place.y |= ((index >> (2 * bit + 1)) & 1) << bit
	return place
