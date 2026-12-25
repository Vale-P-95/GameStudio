# PROTOTYPE - NOT FOR PRODUCTION
class_name SampleLibrary
extends RefCounted
## Loads the samples written by prep_sources.py and builds the demo textures.

const DIR := "/tmp/oltre4k/"
const NAMES: Array[String] = ["stone", "bark", "cloth"]
const CLASSES := {"stone": 1, "bark": 0, "cloth": 2}


static func synth(rd: RenderingDevice, border := 0) -> PageSynth:
	return PageSynth.new(rd, FileAccess.get_file_as_bytes(DIR + "exemplars.bin"),
			FileAccess.get_file_as_bytes(DIR + "histograms.bin"), border)


static func images(mat: String) -> Dictionary:
	var out := {}
	for kind: String in ["albedo", "normal", "surface"]:
		var img := Image.load_from_file(DIR + mat + "_" + kind + ".png")
		img.convert(Image.FORMAT_RGBA8)
		out[kind] = img
	return out


## `rough`: one roughness everywhere instead of the painted one (checks of the highlights).
static func source(rd: RenderingDevice, mat: String, rough := -1.0) -> PageSynth.Source:
	var img := images(mat)
	if rough >= 0.0:
		var surface: Image = img["surface"]
		for y in surface.get_height():
			for x in surface.get_width():
				surface.set_pixel(x, y, Color(rough, surface.get_pixel(x, y).g, 0.0))
	var s := PageSynth.Source.new()
	s.albedo = upload(rd, img["albedo"], true)
	s.normal = upload(rd, img["normal"], false)
	s.surface = upload(rd, img["surface"], false)
	s.material = CLASSES[mat]
	return s


static func upload(rd: RenderingDevice, img: Image, srgb: bool) -> RID:
	var f := RDTextureFormat.new()
	f.width = img.get_width()
	f.height = img.get_height()
	f.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_SRGB if srgb else RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	return rd.texture_create(f, RDTextureView.new(), [img.get_data()])


## Roughness of the base and of its mips, widened by the slopes of the detail they cannot show, so the
## highlights do not change when a page arrives or leaves. The sums alpha^2 + slope^2 are averaged from one
## mip to the next (LEAN), then roughness = (mean(alpha^2 + slope^2) - mean(slope)^2)^(1/4).
## Reads back the 2x pages: done once per texture when it is imported, never in the game.
static func wide_roughness(rd: RenderingDevice, synth: PageSynth, mat: String,
		rough := -1.0) -> Array[Image]:
	var side := 256
	var src := source(rd, mat, rough)
	var scratch := synth.make_target(PageSynth.PAGE, 1)
	var sums := PackedVector3Array()  # slope x, slope y, alpha^2 + slope^2
	sums.resize(side * side)
	var half := PageSynth.PAGE / 2
	for py in side / half:
		for px in side / half:
			synth.fill_page(src, -1, px, py, scratch, Vector2i.ZERO)
			var n := rd.texture_get_data(synth._out[1], 0)
			var r := rd.texture_get_data(synth._out[2], 0)
			for y in PageSynth.PAGE:
				for x in PageSynth.PAGE:
					var i := (y * PageSynth.PAGE + x) * 4
					var nx := n[i] / 127.5 - 1.0
					var ny := n[i + 1] / 127.5 - 1.0
					var nz2 := maxf(1.0 - nx * nx - ny * ny, 0.0025)
					var sum := Vector3(nx / sqrt(nz2), ny / sqrt(nz2), pow(r[i] / 255.0, 4.0) + (nx * nx + ny * ny) / nz2)
					sums[(py * half + y / 2) * side + px * half + x / 2] += sum * 0.25
	for t: RID in [scratch.albedo, scratch.normal, scratch.surface]:
		rd.free_rid(t)
	var out: Array[Image] = []
	while true:
		var img := Image.create_empty(side, side, false, Image.FORMAT_RF)
		for i in side * side:
			var v := sums[i]
			var alpha2 := clampf(v.z - v.x * v.x - v.y * v.y, 0.0, 1.0)
			img.set_pixel(i % side, i / side, Color(pow(alpha2, 0.25), 0, 0))
		out.append(img)
		if side == 1:
			break
		var smaller := PackedVector3Array()
		smaller.resize(side * side / 4)
		for i in side * side:
			smaller[i / side / 2 * (side / 2) + i % side / 2] += sums[i] * 0.25
		sums = smaller
		side /= 2
	return out


## Writes the base maps (and their mips) into a target starting at mip `first`. `rough`: wide_roughness().
static func write_base(synth: PageSynth, mat: String, target: PageSynth.Target, first: int,
		rough: Array[Image] = []) -> void:
	var img := images(mat)
	for mip in range(first, target.mips):
		var side := target.size >> mip
		var a: Image = img["albedo"].duplicate()
		var n: Image = img["normal"].duplicate()
		var s: Image = img["surface"].duplicate()
		if side != a.get_width():
			a.resize(side, side, Image.INTERPOLATE_TRILINEAR)
			n.resize(side, side, Image.INTERPOLATE_TRILINEAR)
			s.resize(side, side, Image.INTERPOLATE_TRILINEAR)
		# surface.g in the source is the material mask; in the cache it is openness, 0.8 = neutral
		for y in side:
			for x in side:
				var r := s.get_pixel(x, y).r if rough.is_empty() else rough[mip - first].get_pixel(x, y).r
				s.set_pixel(x, y, Color(r, 0.8, 0.0, 1.0))
		synth.encode_image(a, 0, target.albedo, Vector2i.ZERO, mip)
		synth.encode_image(n, 1, target.normal, Vector2i.ZERO, mip)
		synth.encode_image(s, 1, target.surface, Vector2i.ZERO, mip)
