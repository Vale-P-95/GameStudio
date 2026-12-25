## ./scatto.sh controlli/matematica/deriva.gd : the real pass_resolve of frazione with a camera that
## stands still. A still stripe of light must stay where it is.
extends SceneTree

const Effect := preload("res://frazione/air_fraction.gd")


func _initialize() -> void:
	for scale: int in [2, 4]:
		for fixed: bool in [false, true]:
			_case(scale, 0.0, fixed)
	quit()


func _tex(rd: RenderingDevice, w: int, h: int, format: int, data: PackedFloat32Array) -> RID:
	var form := RDTextureFormat.new()
	form.width = w
	form.height = h
	form.format = format
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	var bytes: Array[PackedByteArray] = []
	if not data.is_empty():
		if format == RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT:
			var half := PackedByteArray()
			half.resize(data.size() * 2)
			for i in data.size():
				half.encode_half(i * 2, data[i])
			bytes.append(half)
		else:
			bytes.append(data.to_byte_array())
	return rd.texture_create(form, RDTextureView.new(), bytes)


func _case(scale: int, kind: float, fixed: bool) -> void:
	var rd := RenderingServer.create_local_rendering_device()
	var w := 512
	var h := 288
	var sw := w / scale
	var sh := h / scale
	var read := func(f: String) -> String:
		return FileAccess.get_file_as_string("res://frazione/" + f) + "\n"
	var finder := (
		"layout(set = 0, binding = 4) uniform sampler2D depth_map;\n"
		+ "ivec2 chosen_pixel_uv(ivec2 texel) { return chosen_pixel(depth_map, texel, SCALE); }\n"
	)
	var source := RDShaderSource.new()
	source.source_compute = (
		"#version 450\nlayout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;\n"
		+ "#define SCALE %d\n" % scale + read.call("common.glslinc") + finder
		+ read.call("pass_resolve.glslinc")
	)
	if fixed:
		# Proposed cure: move the reading by the offset between the chosen pixel and the texel.
		source.source_compute = source.source_compute.replace(
			"/ float(SCALE) - 0.5;\n\t\t\tivec2 base",
			"/ float(SCALE) - 0.5 + vec2(texel) - ((vec2(pixel) + 0.5) / float(SCALE) - 0.5);\n\t\t\tivec2 base"
		)
		assert("vec2(texel) - ((vec2" in source.source_compute)
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
	var shader := rd.shader_create_from_spirv(spirv)
	var pipe := rd.compute_pipeline_create(shader)
	# Camera at the origin, looking along -z, near 0.05 far 900, tan half fov 1 and 0.5625.
	var near := 0.05
	var far := 900.0
	var tan_half := Vector2(1.0, 0.5625)
	var planes := Vector2(near * far / (far - near), near / (far - near))
	var f := PackedFloat32Array()
	for i in 2:
		f.append_array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
	f.resize(16 * 6)
	f.append_array([0, 0, 0, 0, tan_half.x, tan_half.y, planes.x, planes.y])
	f.append_array([tan_half.x, tan_half.y, 5, 1.0, 0, 1, 0, 1, 0, 0, 0, 0])
	f.append_array([0, 8, 1500, 1, 0, 0, 0, 0, 5, 0.1, 12, 0.35])
	f.append_array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, w, h, sw, sh])
	var buffer := rd.storage_buffer_create(f.size() * 4, f.to_byte_array())
	# Depth: the sky, or a flat ground 4 m under the eye in the lower half.
	var depth := PackedFloat32Array()
	depth.resize(w * h)
	for y in h:
		var down := (y + 0.5) / h * 2.0 - 1.0
		var z := 4.0 / (down * tan_half.y) if down > 0.02 and kind < 0.0 else 1e9
		for x in w:
			depth[y * w + x] = maxf(planes.x / z - planes.y, 0.0) if z < far else 0.0
	var depth_map := _tex(rd, w, h, RenderingDevice.DATA_FORMAT_R32_SFLOAT, depth)
	# Raw map as the march writes it: the value belongs to the ray of the chosen pixel.
	var raw := PackedFloat32Array()
	raw.resize(sw * sh * 4)
	for y in sh:
		for x in sw:
			var px := Vector2i(x * scale, y * scale)
			var best := depth[px.y * w + px.x]
			var nearest := (x + y) & 1 == 0
			for j in scale:
				for i in scale:
					var d := depth[(y * scale + j) * w + x * scale + i]
					if (d > best) if nearest else (d < best):
						best = d
						px = Vector2i(x * scale + i, y * scale + j)
			var stretch := Vector3(((px.x + 0.5) / w * 2 - 1) * tan_half.x, (1 - (px.y + 0.5) / h * 2) * tan_half.y, -1).length()
			var dist := 1500.0 if best <= 0.0 else planes.x / (best + planes.y) * stretch
			raw[(y * sw + x) * 4] = clampf(1.0 - absf(px.x + 0.5 - 256.0) / 24.0, 0.0, 1.0)
			raw[(y * sw + x) * 4 + 2] = dist
			raw[(y * sw + x) * 4 + 3] = minf(dist, 100.0)
	var form := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	var raw_map := _tex(rd, sw, sh, form, raw)
	var history: Array[RID] = [_tex(rd, sw, sh, form, raw), _tex(rd, sw, sh, form, raw)]
	var sampler := rd.sampler_create(RDSamplerState.new())
	for frame in 120:
		var parts: Array[RDUniform] = []
		var given := [[buffer], [sampler, raw_map], [sampler, history[frame & 1]], [history[1 - (frame & 1)]], [sampler, depth_map]]
		var types := [RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 1, 1, RenderingDevice.UNIFORM_TYPE_IMAGE, 1]
		for b in 5:
			var one := RDUniform.new()
			one.binding = b
			one.uniform_type = types[b] if types[b] != 1 else RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
			for id: RID in given[b]:
				one.add_id(id)
			parts.append(one)
		var group := rd.uniform_set_create(parts, shader, 0)
		var list := rd.compute_list_begin()
		rd.compute_list_bind_compute_pipeline(list, pipe)
		rd.compute_list_bind_uniform_set(list, group, 0)
		rd.compute_list_dispatch(list, ceili(sw / 8.0), ceili(sh / 8.0), 1)
		rd.compute_list_end()
		rd.submit()
		rd.sync()
	var out := rd.texture_get_data(history[0], 0)
	var line := ""
	for y: int in [sh / 4, sh * 3 / 4]:
		var m0 := Vector2.ZERO
		var m1 := Vector2.ZERO
		var top0 := 0.0
		var top1 := 0.0
		for x in sw:
			var a := raw[(y * sw + x) * 4]
			var b := out.decode_half((y * sw + x) * 8)
			m0 += Vector2(a * (x + 0.5) * scale, a)
			m1 += Vector2(b * (x + 0.5) * scale, b)
			top0 = maxf(top0, a)
			top1 = maxf(top1, b)
		line += "  row %d: moved %.2f px, top %.2f -> %.2f;" % [y, m1.x / m1.y - m0.x / m0.y, top0, top1]
	print("scale %d %s, 120 frames, camera still:%s" % [scale, "with the cure" if fixed else "as written", line])
	for rid: RID in [raw_map, history[0], history[1], depth_map, sampler, buffer, pipe, shader]:
		rd.free_rid(rid)
	rd.free()
