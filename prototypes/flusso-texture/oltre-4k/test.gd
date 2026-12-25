# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Proofs: encoder validity and PSNR, block means, seams, determinism, agreement between levels.
## Run on a real or software Vulkan device: test.tscn. Exit code 1 if a proof fails.


var rd: RenderingDevice
var failed := false


func _ready() -> void:
	rd = RenderingServer.get_rendering_device()
	var synth := SampleLibrary.synth(rd)
	_dump(synth)
	_encoder(synth)
	for mat in SampleLibrary.NAMES:
		_means(synth, mat)
		for rough: float in [0.3, 0.6]:
			_highlights(synth, mat, rough)
	_seams(SampleLibrary.synth(rd, 4))
	print("RESULT ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		print("  FAIL ", what)


# Finest pages for light.py: the same lights on the detail and on the coarser levels.
func _dump(synth: PageSynth) -> void:
	var target := synth.make_target(128, 1)
	for mat in SampleLibrary.NAMES:
		var src := SampleLibrary.source(rd, mat)
		for page: Vector2i in [Vector2i(2, 2), Vector2i(5, 3), Vector2i(9, 11)]:
			synth.fill_page(src, -3, page.x, page.y, target, Vector2i.ZERO)
			for k in 3:
				_image(synth._out[k]).save_png("%spage_%s_%d_%d_%d.png" % [SampleLibrary.DIR, mat, page.x, page.y, k])


# ---- encoder ----
func _encoder(synth: PageSynth) -> void:
	var cases := {}
	for mat in SampleLibrary.NAMES:
		var target := synth.make_target(128, 1)
		synth.fill_page(SampleLibrary.source(rd, mat), -3, 6, 6, target, Vector2i.ZERO)
		cases[mat + " page"] = [_image(synth._out[0]), _image(synth._out[1])]
		var img := SampleLibrary.images(mat)
		cases[mat + " base"] = [img["albedo"], img["normal"]]
	cases["hard case"] = [_hard(), _hard()]
	for key: String in cases:
		var a: Image = cases[key][0]
		var n: Image = cases[key][1]
		var fast := _roundtrip(synth, a, 0, false)
		var full := _roundtrip(synth, a, 0, true)
		var godot: Image = a.duplicate()
		godot.compress_from_channels(Image.COMPRESS_BPTC, Image.USED_CHANNELS_RGBA)
		var valid := _valid_bc7(full)
		full.decompress()
		fast.decompress()
		var kind := godot.get_format()
		godot.decompress()
		var bc5 := _roundtrip(synth, n, 1, true)
		bc5.decompress()
		var g5: Image = n.duplicate()
		g5.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RG)
		var kind5 := g5.get_format()
		g5.decompress()
		var ours := _psnr(a, full, 3)
		var theirs := _psnr(a, godot, 3)
		print("%-11s BC7 mode6 %.2f  mode6+1 %.2f  Godot(%d) %.2f dB | BC5 %.2f  Godot(%d) %.2f dB | modes %s" % [key,
				_psnr(a, fast, 3), ours, kind, theirs, _psnr(n, bc5, 2), kind5, _psnr(n, g5, 2), valid])
		_check(valid["other"] == 0, "unexpected BC7 mode")
		_check(ours > theirs - 1.5 or ours > 45.0, "BC7 more than 1.5 dB under Godot")


func _roundtrip(synth: PageSynth, img: Image, format: int, mode1: bool) -> Image:
	synth.use_mode1 = mode1
	var side := img.get_width()
	var tex := synth._block_texture(side, 1, RenderingDevice.DATA_FORMAT_BC7_UNORM_BLOCK if format == 0
			else RenderingDevice.DATA_FORMAT_BC5_UNORM_BLOCK)
	synth.encode_image(img, format, tex)
	var bytes := rd.texture_get_data(tex, 0)
	rd.free_rid(tex)
	synth.use_mode1 = true
	return Image.create_from_data(side, side, false, Image.FORMAT_BPTC_RGBA if format == 0 else Image.FORMAT_RGTC_RG, bytes)


func _valid_bc7(img: Image) -> Dictionary:
	var out := {"mode 6": 0, "mode 1": 0, "other": 0}
	var data := img.get_data()
	for i in range(0, data.size(), 16):
		var b := data[i]
		out["mode 6" if b & 127 == 64 else "mode 1" if b & 3 == 2 else "other"] += 1
	return out


func _psnr(a: Image, b: Image, channels: int) -> float:
	var pa: Image = a.duplicate()
	var pb: Image = b.duplicate()
	pa.convert(Image.FORMAT_RGBA8)
	pb.convert(Image.FORMAT_RGBA8)
	var da := pa.get_data()
	var db := pb.get_data()
	var sum := 0.0
	for i in range(0, da.size(), 4):
		for c in channels:
			var d := da[i + c] - db[i + c]
			sum += d * d
	return 10.0 * log(255.0 * 255.0 / maxf(sum / (da.size() / 4 * channels), 1e-9)) / log(10.0)


# Two coloured edges, gradients and noise: worst cases for one line per block.
func _hard() -> Image:
	var img := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for y in 64:
		for x in 64:
			var c := Color(x / 63.0, y / 63.0, 0.5)
			if y < 32:
				c = Color(0.8, 0.2, 0.1) if (x * 3 + y * 2) % 23 < 11 else Color(0.1, 0.4, 0.9)
			elif x > 32:
				c = Color(rng.randf(), rng.randf(), rng.randf())
			img.set_pixel(x, y, c)
	return img


# ---- finer page averaged down = base ----
func _image(tex: RID) -> Image:
	var f := rd.texture_get_format(tex)
	return Image.create_from_data(f.width, f.height, false, Image.FORMAT_RGBA8, rd.texture_get_data(tex, 0))


func _lin(v: float) -> float:
	return v / 12.92 if v <= 0.04045 else pow((v + 0.055) / 1.055, 2.4)


func _srgb(v: float) -> float:
	return v * 12.92 if v <= 0.0031308 else 1.055 * pow(v, 1.0 / 2.4) - 0.055


# Linear albedo, roughness and slopes of an s x s block, averaged.
func _block(a: PackedByteArray, n: PackedByteArray, r: PackedByteArray, side: int, x0: int, y0: int, s: int) -> Array:
	var out := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	out.append(0.0)  # alpha^2 + slope^2: what makes the highlight, the same at every level
	for y in range(y0, y0 + s):
		for x in range(x0, x0 + s):
			var i := (y * side + x) * 4
			for c in 3:
				out[c] += _lin(a[i + c] / 255.0)
			out[3] += r[i] / 255.0
			var nx := n[i] / 127.5 - 1.0
			var ny := n[i + 1] / 127.5 - 1.0
			var nz := maxf(sqrt(maxf(1.0 - nx * nx - ny * ny, 0.0)), 0.05)
			out[4] += nx / nz
			out[5] += ny / nz
			out[6] += pow(r[i] / 255.0, 4.0) + (nx * nx + ny * ny) / (nz * nz)
	for k in 7:
		out[k] /= s * s
	return out


func _openness(r: PackedByteArray, x0: int, y0: int, s: int) -> float:
	var sum := 0.0
	for y in range(y0, y0 + s):
		for x in range(x0, x0 + s):
			sum += r[(y * 128 + x) * 4 + 1] / 255.0
	return sum / (s * s)


func _means(synth: PageSynth, mat: String) -> void:
	var src := SampleLibrary.source(rd, mat)
	var base := SampleLibrary.images(mat)
	var ba: PackedByteArray = base["albedo"].get_data()
	var bn: PackedByteArray = base["normal"].get_data()
	var br: PackedByteArray = base["surface"].get_data()
	var target := synth.make_target(128, 1)
	for level: int in [-1, -2, -3]:
		var s := 1 << -level
		var n := 128 / s
		var page := 64 * s / 128     # the page that starts at base texel 64, 64
		synth.fill_page(src, level, page, page, target, Vector2i.ZERO)
		var raw := [_image(synth._out[0]), _image(synth._out[1]), _image(synth._out[2])]
		var packed := [Image.create_from_data(128, 128, false, Image.FORMAT_BPTC_RGBA, rd.texture_get_data(target.albedo, 0)),
				Image.create_from_data(128, 128, false, Image.FORMAT_RGTC_RG, rd.texture_get_data(target.normal, 0)),
				Image.create_from_data(128, 128, false, Image.FORMAT_RGTC_RG, rd.texture_get_data(target.surface, 0))]
		var line := "%-6s %dx" % [mat, s]
		for stage: Array in [["computed", raw], ["after BC", packed]]:
			var d := []
			for img: Image in stage[1]:
				if img.is_compressed():
					img.decompress()
				img.convert(Image.FORMAT_RGBA8)
				d.append(img.get_data())
			var colour := 0.0
			var colour_max := 0.0
			var rough := 0.0
			var open := 0.0
			var tilt := 0.0
			var bias := Vector3.ZERO
			for y in n:
				for x in n:
					var m := _block(d[0], d[1], d[2], 128, x * s, y * s, s)
					var b := _block(ba, bn, br, 256, 64 + x, 64 + y, 1)
					for c in 3:
						var e := (_srgb(m[c]) - _srgb(b[c])) * 255.0
						colour += e * e
						colour_max = maxf(colour_max, absf(e))
						bias[c] += e / (n * n)
					open = maxf(open, absf(_openness(d[2], x * s, y * s, s) - 0.8) * 255.0)
					rough = maxf(rough, absf(m[3] - b[3]) * 255.0)
					var u := Vector3(m[4], m[5], 1.0).normalized()
					var v := Vector3(b[4], b[5], 1.0).normalized()
					tilt += rad_to_deg(u.angle_to(v)) / (n * n)
			colour = sqrt(colour / (n * n * 3))
			line += " | %s: colour rms %.2f max %.1f bias %.2f, rough max %.1f, openness max %.1f, normal mean %.2f deg" % [stage[0], colour,
					colour_max, maxf(absf(bias.x), maxf(absf(bias.y), absf(bias.z))), rough, open, tilt]
			if stage[0] == "computed":
				_check(colour_max <= 1.5, "block mean differs from the base")
				_check(rough <= 1.5 or s < 8, "roughness of the finest level differs from the base")
		print(line)
	rd.free_rid(target.albedo)
	rd.free_rid(target.normal)
	rd.free_rid(target.surface)


# ---- the same highlight at every level ----
# Width of the highlight of a base texel, micro roughness and slopes together, written as a roughness.
func _highlights(synth: PageSynth, mat: String, rough: float) -> void:
	var src := SampleLibrary.source(rd, mat, rough)
	var target := synth.make_target(128, 1)
	var width := {1: PackedFloat32Array()}
	var wide := SampleLibrary.wide_roughness(rd, synth, mat, rough)[0]
	for i in 256:
		width[1].append(wide.get_pixel(64 + i % 16, 64 + i / 16).r)
	for level: int in [-1, -2, -3]:
		var s := 1 << -level
		synth.fill_page(src, level, s / 2, s / 2, target, Vector2i.ZERO)  # Starts at base texel 64, 64.
		var d := [_image(synth._out[0]).get_data(), _image(synth._out[1]).get_data(), _image(synth._out[2]).get_data()]
		width[s] = PackedFloat32Array()
		for i in 256:
			var m := _block(d[0], d[1], d[2], 128, i % 16 * s, i / 16 * s, s)
			width[s].append(pow(clampf(m[6] - m[4] * m[4] - m[5] * m[5], 0.0, 1.0), 0.25))
	var line := "%-6s roughness %.1f, highlight width against 8x (mean, worst):" % [mat, rough]
	var plain := 0.0
	for s: int in [4, 2, 1]:
		var worst := 0.0
		var mean := 0.0
		for i in 256:
			var off := absf(width[s][i] - width[8][i])
			worst = maxf(worst, off)
			mean += off / 256
			plain += absf(rough - width[8][i]) / 768
		line += "  %dx %.3f, %.3f" % [s, mean, worst]
		_check(mean < 0.02, "highlights differ between levels")
	print(line + "  | base as it was: %.3f" % plain)
	for t: RID in [target.albedo, target.normal, target.surface]:
		rd.free_rid(t)


# ---- seams and determinism ----
func _seams(synth: PageSynth) -> void:
	for mat in SampleLibrary.NAMES:
		var src := SampleLibrary.source(rd, mat)
		for level: int in [-1, -2, -3]:
			var a := _page(synth, src, level, 1, 1)
			var right := _page(synth, src, level, 2, 1) if level < -1 else _page(synth, src, level, 0, 1)
			var below := _page(synth, src, level, 1, 2) if level < -1 else _page(synth, src, level, 1, 0)
			var again := _page(synth, src, level, 1, 1)
			var worst := 0
			# pages carry 4 border texels: the 8 texels around the shared edge exist in both
			for k in 3:
				for i in 136:
					for j in 8:
						for c in 4:
							var here := 128 + j if level < -1 else j
							var there := j if level < -1 else 128 + j
							worst = maxi(worst, absi(a[k][(i * 136 + here) * 4 + c] - right[k][(i * 136 + there) * 4 + c]))
							worst = maxi(worst, absi(a[k][(here * 136 + i) * 4 + c] - below[k][(there * 136 + i) * 4 + c]))
			print("%-6s level %d: largest difference on shared texels %d/255, same page twice identical: %s" % [mat, level, worst, a == again])
			_check(worst <= 1 and a == again, "seam or determinism")


func _page(synth: PageSynth, src: PageSynth.Source, level: int, x: int, y: int) -> Array:
	var target := synth.make_target(136, 1)
	synth.fill_page(src, level, x, y, target, Vector2i.ZERO)
	var out := []
	for k in 3:
		out.append(rd.texture_get_data(synth._out[k], 0))
	for t: RID in [target.albedo, target.normal, target.surface]:
		rd.free_rid(t)
	return out
