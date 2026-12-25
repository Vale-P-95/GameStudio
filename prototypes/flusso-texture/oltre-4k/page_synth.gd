# PROTOTYPE - NOT FOR PRODUCTION
class_name PageSynth
extends RefCounted
## GPU synthesis of virtual texture pages finer than the source, compressed to BC7 / BC5.
## All work is on the RenderingDevice passed in; nothing is read back.

const PAGE := 128          # payload side of a page, texels
const MARGIN := 10         # base texels around a page: 4 Jacobi steps x 2 + spline radius 2
const ITERATIONS := 4      # must stay even (result in buffer A)
const ORIENT_PAD := 32
const DETAIL_PAD := 2      # base texels around the region on the 8x grid: horizon reach

## Base textures of one material, level 0.
class Source extends RefCounted:
	var albedo: RID      # RGBA8 sRGB
	var normal: RID      # RGBA8, tangent space, +Y up
	var surface: RID     # RGBA8: r roughness, g material mask
	var material: int    # 0 wood/bark, 1 stone, 2 cloth
	var base_mm := 1.667 # millimetres per base texel

## The three block textures that receive pages (BC7 sRGB, BC5, BC5).
class Target extends RefCounted:
	var albedo: RID
	var normal: RID
	var surface: RID
	var size: int
	var mips: int

var rd: RenderingDevice
var border := 0            # gutter texels added around the payload (multiple of 4)
var detail_amount := 1.0
var use_mode1 := true
var lock_relief := true    # false: relief wider than 2 base texels is kept, normals no longer average back
var stats := {}            # counts of the last fill_page

var _synth: RID
var _synth_pipe: RID
var _bc: RID
var _bc_pipe: RID
var _sampler: RID
var _buffers: Array[RID] = []
var _out: Array[RID] = []          # rgba8 page images
var _blocks: Array[RID] = []       # rgba32ui block images
var _side := 0
var _sets := {}


## `ex` and `lut`: Gaussianised exemplars and inverse histograms (prep_sources.py).
func _init(device: RenderingDevice, ex: PackedByteArray, lut: PackedByteArray, border_texels := 0) -> void:
	rd = device
	border = border_texels
	_side = PAGE + 2 * border
	_synth = _compile("res://shaders/synth.comp")
	_synth_pipe = rd.compute_pipeline_create(_synth)
	_bc = _compile("res://shaders/bc.comp")
	_bc_pipe = rd.compute_pipeline_create(_bc)
	_sampler = rd.sampler_create(RDSamplerState.new())
	var fine := (_side + 2 * 8 * (MARGIN + 1))  # widest fine region over the levels
	var region := PAGE / 2 + 2 * (MARGIN + border)
	var super_side := (region + 2 * DETAIL_PAD) * 8
	_buffers = [
		rd.storage_buffer_create(ex.size(), ex),
		rd.storage_buffer_create(lut.size(), lut),
		rd.storage_buffer_create((region + 2 * ORIENT_PAD) * (region + 2 * ORIENT_PAD) * 16),
		rd.storage_buffer_create(fine * fine * 32),
		rd.storage_buffer_create(region * region * 32),
		rd.storage_buffer_create(region * region * 32),
		rd.storage_buffer_create(region * region * 32),
		rd.storage_buffer_create(super_side * super_side * 8),
		rd.storage_buffer_create(super_side * super_side * 8),
	]
	for i in 3:
		_out.append(_image(_side, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM))
		_blocks.append(_image(_side / 4, RenderingDevice.DATA_FORMAT_R32G32B32A32_UINT))


## Creates the cache textures (size multiple of the page side).
func make_target(size: int, mips: int) -> Target:
	var t := Target.new()
	t.size = size
	t.mips = mips
	t.albedo = _block_texture(size, mips, RenderingDevice.DATA_FORMAT_BC7_SRGB_BLOCK)
	t.normal = _block_texture(size, mips, RenderingDevice.DATA_FORMAT_BC5_UNORM_BLOCK)
	t.surface = _block_texture(size, mips, RenderingDevice.DATA_FORMAT_BC5_UNORM_BLOCK)
	return t


## Synthesises page (page_x, page_y) of `level` (-1 = 2x, -2 = 4x, -3 = 8x) and writes its
## blocks into `target` at texel `at` of mip `mip`.
func fill_page(source: Source, level: int, page_x: int, page_y: int,
		target: Target, at: Vector2i, mip := 0) -> void:
	assert(level >= -3 and level <= -1)
	var s := 1 << -level
	var extra := ceili(float(border) / s)
	var base_page := PAGE / s
	var origin := Vector2i(page_x, page_y) * base_page - Vector2i.ONE * (MARGIN + extra)
	var region := base_page + 2 * (MARGIN + extra)
	var out_origin := Vector2i(page_x, page_y) * PAGE - Vector2i.ONE * border
	var key := source.get_instance_id()
	if not _sets.has(key):
		_sets[key] = _synth_set(source)
	var oside := region + 2 * ORIENT_PAD
	var fine := region * s
	var pad := DETAIL_PAD
	var wide := (region + 2 * pad) * 8
	var passes: Array = [[0, oside, 0], [7, wide, 0], [8, wide, 0], [1, fine, 0], [2, region, 0]]
	for i in ITERATIONS:
		passes.append([3, region, i & 1])
	passes.append_array([[4, fine, 0], [5, region, 0], [6, _side, 0]])

	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _synth_pipe)
	rd.compute_list_bind_uniform_set(list, _sets[key], 0)
	var invocations := 0
	for p: Array in passes:
		var pc := PackedByteArray()
		pc.resize(56)
		var ints := [origin.x, origin.y, out_origin.x, out_origin.y, p[0], s, region, _side,
				source.material, p[2]]
		for i in ints.size():
			pc.encode_s32(i * 4, ints[i])
		pc.encode_float(40, source.base_mm)
		pc.encode_float(44, detail_amount)
		pc.encode_s32(48, 1 if lock_relief else 0)
		pc.encode_s32(52, pad)
		rd.compute_list_set_push_constant(list, pc, pc.size())
		var groups := ceili(p[1] / 8.0)
		rd.compute_list_dispatch(list, groups, groups, 1)
		rd.compute_list_add_barrier(list)
		invocations += p[1] * p[1]
	rd.compute_list_end()

	for i in 3:
		_encode(_out[i], _blocks[i], _side, 0 if i == 0 else 1)
		var dst: RID = [target.albedo, target.normal, target.surface][i]
		_copy_blocks(_blocks[i], dst, _side, at, mip)
	stats = {
		"dispatches": passes.size() + 3, "invocations": invocations,
		"region_base": region, "region_fine": fine,
		"detail_samples": wide * wide,
		"blocks": 3 * (_side / 4) * (_side / 4),
	}


## Compresses an image (RGBA8) with the GPU encoder into `target_tex` at `at` / `mip`.
## format: 0 = BC7, 1 = BC5 (red, green).
func encode_image(img: Image, format: int, target_tex: RID, at := Vector2i.ZERO, mip := 0) -> void:
	var w := img.get_width()
	var src := _image(w, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, img.get_data())
	var blocks := _image((w + 3) / 4, RenderingDevice.DATA_FORMAT_R32G32B32A32_UINT)
	_encode(src, blocks, w, format)
	_copy_blocks(blocks, target_tex, w, at, mip)
	rd.free_rid(src)
	rd.free_rid(blocks)


func _encode(src: RID, blocks: RID, width: int, format: int) -> void:
	var set_rid := rd.uniform_set_create([_uniform(0, RenderingDevice.UNIFORM_TYPE_IMAGE, [src]),
			_uniform(1, RenderingDevice.UNIFORM_TYPE_IMAGE, [blocks])], _bc, 0)
	var pc := PackedInt32Array([format, 1 if use_mode1 else 0, 0, 0]).to_byte_array()
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _bc_pipe)
	rd.compute_list_bind_uniform_set(list, set_rid, 0)
	rd.compute_list_set_push_constant(list, pc, pc.size())
	var groups := ceili((width + 3) / 4 / 8.0)
	rd.compute_list_dispatch(list, groups, groups, 1)
	rd.compute_list_end()
	rd.free_rid(set_rid)


# Vulkan copies rgba32ui texels into 128 bit blocks: extent in source texels, offset in dst texels.
func _copy_blocks(blocks: RID, dst: RID, width: int, at: Vector2i, mip: int) -> void:
	var n := (width + 3) / 4
	var err := rd.texture_copy(blocks, dst, Vector3.ZERO, Vector3(at.x, at.y, 0),
			Vector3(n, n, 1), 0, mip, 0, 0)
	assert(err == OK)


func _synth_set(source: Source) -> RID:
	var u: Array[RDUniform] = []
	var i := 0
	for tex: RID in [source.albedo, source.normal, source.surface]:
		u.append(_uniform(i, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_sampler, tex]))
		i += 1
	for k in 7:
		u.append(_uniform(i, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, [_buffers[k]]))
		i += 1
	for img: RID in _out:
		u.append(_uniform(i, RenderingDevice.UNIFORM_TYPE_IMAGE, [img]))
		i += 1
	for k in [7, 8]:
		u.append(_uniform(i, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, [_buffers[k]]))
		i += 1
	return rd.uniform_set_create(u, _synth, 0)


func _uniform(binding: int, type: RenderingDevice.UniformType, ids: Array) -> RDUniform:
	var u := RDUniform.new()
	u.binding = binding
	u.uniform_type = type
	for id: RID in ids:
		u.add_id(id)
	return u


func _compile(path: String) -> RID:
	var src := RDShaderSource.new()
	src.source_compute = FileAccess.get_file_as_string(path)
	var spirv := rd.shader_compile_spirv_from_source(src)
	if spirv.compile_error_compute != "":
		push_error(path + ": " + spirv.compile_error_compute)
	return rd.shader_create_from_spirv(spirv)


func _image(side: int, format: RenderingDevice.DataFormat, data := PackedByteArray()) -> RID:
	var f := RDTextureFormat.new()
	f.width = side
	f.height = side
	f.format = format
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT \
			| RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	return rd.texture_create(f, RDTextureView.new(), [] if data.is_empty() else [data])


func _block_texture(side: int, mips: int, format: RenderingDevice.DataFormat) -> RID:
	var f := RDTextureFormat.new()
	f.width = side
	f.height = side
	f.mipmaps = mips
	f.format = format
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT \
			| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	return rd.texture_create(f, RDTextureView.new())
