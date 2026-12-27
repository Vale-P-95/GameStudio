## Does again, without the land, the frames written by `recorder.gd`: to try other shaders in
## seconds, count what they read, and measure how far they go from a picture left to settle.
## ./ripeti.sh da=/recorded/view con=/folder/of/the/effect uscita=/file [q=1] [fermo=40]
## da: a folder with 00, 01, ... in it. fermo=N: the first frame N times, only the last is saved.
## Otherwise all the frames in a row, as if walking. Pictures are floats (rgb), size in the log.
## assesta=N: each frame of the walk N times on the spot, the picture that walking should give.
## nebbia=0: without the fog that flows.
## conta=1 counts the reads, tempo=1 gives the time of each pass on this machine.
extends SceneTree

const WIDE := RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
const LONE := RenderingDevice.DATA_FORMAT_R32_SFLOAT
const HALVES := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
const FLOW: Array[String] = ["near_map", "far_map", "near_ground", "far_ground", "wake"]
## Places in the data of air_data.glslinc, in rows of four floats.
const PAST := 26
const SUN := 35
const LIT := 36
const SHADE := 37
const SIZES := 51
const FOG_ON := 42

var _options := {
	"da": "",
	"con": "",
	"uscita": "",
	"q": "1",
	"fermo": "0",
	"conta": "0",
	"tempo": "0",
	"nebbia": "1",
	"assesta": "1"
}
var _rd: RenderingDevice
var _old_clouds: Object


## Stands in for HeavyAir.
class Still:
	extends RefCounted
	var near_map: RID
	var far_map: RID
	var near_ground: RID
	var far_ground: RID
	var noise_map: RID
	var wake: RID
	var version := 1

	func wake_map() -> RID:
		return wake


class StillClouds:
	extends RefCounted
	var map: RID


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for word in OS.get_cmdline_user_args():
		var pair := word.split("=")
		_options[pair[0]] = pair[1]
	_rd = RenderingServer.get_rendering_device()
	var folder: String = _options["con"]
	var kit_script: GDScript = load(folder.path_join("gpu_kit.gd"))
	kit_script.set("count_reads", _options["conta"] == "1")
	kit_script.set("mark_time", _options["tempo"] == "1")
	var made := GDScript.new()
	made.source_code = (
		'extends "%s"\nfunc _has_atlas() -> bool:\n\treturn _atlas.atlas.is_valid()\n'
		% folder.path_join("living_air_effect.gd")
	)
	made.resource_path = folder.path_join("still_effect.gd")
	made.reload()
	var air: CompositorEffect = made.new()
	var level: Array = air.get("LEVELS")[int(_options["q"])]
	air.set("quality", int(_options["q"]))
	if int(level[0]) < 10:
		# An older effect, that counts in pixels and compiles all at once.
		air.set("_scale", level[0])
		air.set("_history", level[1])
	air.call("_setup")
	var flow := Still.new()
	if _options["nebbia"] == "1":
		air.set("heavy", flow)
	var frames := DirAccess.get_directories_at(_options["da"])
	var still := int(_options["fermo"])
	var kit: Object = air.get("_kit")
	var told := {}
	var before := PackedInt32Array()
	var out := FileAccess.open(_options["uscita"], FileAccess.WRITE)
	var many := still if still > 0 else frames.size()
	var settled := maxi(int(_options["assesta"]), 1)
	many *= settled
	var kept: Array[RID] = []
	var data := PackedFloat32Array()
	var color: RID
	var color_bytes: PackedByteArray
	var screen: Vector2i
	for i in many:
		if i == 0 or (still == 0 and i % settled == 0):
			var from: String = _options["da"].path_join(frames[0 if still > 0 else i / settled])
			for rid in kept:
				_rd.free_rid(rid)
			kept.clear()
			var sizes: Dictionary = JSON.parse_string(
				FileAccess.get_file_as_string(from.path_join("sizes.json"))
			)
			screen = Vector2i(sizes["screen"][0], sizes["screen"][1])
			if i == 0:
				air.call("_make_targets", screen)
			color_bytes = _halves(from.path_join("color.bin"))
			color = _load(from, "color", sizes, HALVES, color_bytes)
			var depth := _load(from, "depth", sizes, LONE)
			var shadow := _load(from, "shadow", sizes, LONE)
			var clouds := _load_mips(from, sizes)
			kept = [color, depth, shadow, clouds]
			air.get("_atlas").set("atlas", shadow)
			if i == 0:
				_old_clouds = air.get("_clouds")
			var held := StillClouds.new()
			held.map = clouds
			air.set("_clouds", null)
			_swap_clouds(air, held)
			for name in FLOW:
				var one := _load(from, name, sizes, WIDE)
				kept.append(one)
				flow.set(name, one)
			var solid := _load(from, "noise_map", sizes, WIDE)
			kept.append(solid)
			flow.noise_map = solid
			data = FileAccess.get_file_as_bytes(from.path_join("data.bin")).to_float32_array()
		else:
			_rd.texture_update(color, 0, color_bytes)
		flow.version += 1 if still == 0 else 0
		var row := func(at: int) -> int: return at * 4
		data[row.call(PAST) + 2] = i
		data[row.call(PAST) + 3] = 1.0 if i > 0 else 0.0
		if still > 0 or i % settled > 0:
			var cam := Projection(
				_column(data, 0), _column(data, 4), _column(data, 8), _column(data, 12)
			)
			var back := Projection(Transform3D(cam).affine_inverse())
			for c in 4:
				for k in 4:
					data[16 + c * 4 + k] = back[c][k]
		data[row.call(SUN) + 3] = level[2]
		data[row.call(LIT) + 3] = level[3]
		data[row.call(SHADE) + 3] = level[4]
		data[row.call(SIZES) + 2] = ceilf(screen.x / float(air.get("_scale")))
		data[row.call(SIZES) + 3] = ceilf(screen.y / float(air.get("_scale")))
		var bytes := data.to_byte_array()
		_rd.buffer_update(air.get("_buffer"), 0, bytes.size(), bytes)
		air.set("_frame", i)
		if _options["conta"] == "1" and i == many - 1:
			before = _rd.buffer_get_data(kit.get("counters")).to_int32_array()
		air.call("_draw", kept[1], color, screen)
		if i == many - 1 or (still == 0 and i % settled == settled - 1):
			out.store_buffer(_rd.texture_get_data(color, 0))
		if _options["tempo"] == "1":
			await RenderingServer.frame_post_draw
			_read_times(told)
	if _options["conta"] == "1":
		var after := _rd.buffer_get_data(kit.get("counters")).to_int32_array()
		_tell_reads(air, before, after, screen)
	for name: String in told:
		(told[name] as Array).sort()
		print("tempo %s %.2f" % [name, told[name][told[name].size() / 2]])
	print("ripeti: %dx%d, %d fotogrammi" % [screen.x, screen.y, 1 if still > 0 else many])
	out.close()
	OS.kill(OS.get_process_id())


## `_clouds` is typed: only its map is changed.
func _swap_clouds(air: Object, held: StillClouds) -> void:
	_old_clouds.set("map", held.map)
	air.set("_clouds", _old_clouds)


func _tell_reads(
	air: Object, before: PackedInt32Array, after: PackedInt32Array, screen: Vector2i
) -> void:
	var names: Array = (air.get("_shaders") as Dictionary).keys()
	var bigger := 2560.0 * 1440.0 / (screen.x * screen.y)
	var total := 0.0
	var line := "letture QHD"
	for i in names.size():
		var at := (i + 2) * 3
		var points := after[at + 2] - before[at + 2]
		if points <= 0:
			continue
		var reads := float(after[at] + after[at + 1] - before[at] - before[at + 1])
		var fixed: bool = names[i] in ["blocks", "roof", "table"]
		total += reads * (1.0 if fixed else bigger)
		line += (
			" | %s %.1f M (%.1f a punto)"
			% [names[i], reads * (1.0 if fixed else bigger) / 1e6, reads / points]
		)
	print(line, " | TOTALE %.1f M" % (total / 1e6))


func _read_times(told: Dictionary) -> void:
	var last := 0
	for k in _rd.get_captured_timestamps_count():
		var name := _rd.get_captured_timestamp_name(k)
		if not name.begins_with("aria "):
			continue
		var now := _rd.get_captured_timestamp_gpu_time(k)
		if name != "aria begins":
			told.get_or_add(name, []).append((now - last) / 1e6)
		last = now


static func _column(data: PackedFloat32Array, at: int) -> Vector4:
	return Vector4(data[at], data[at + 1], data[at + 2], data[at + 3])


static func _halves(path: String) -> PackedByteArray:
	var wide := FileAccess.get_file_as_bytes(path)
	var picture := (
		Image.create_from_data(wide.size() / 16, 1, false, Image.FORMAT_RGBAF, wide)
		if wide.size() / 16 <= 16384
		else null
	)
	if picture != null:
		picture.convert(Image.FORMAT_RGBAH)
		return picture.get_data()
	var out := PackedByteArray()
	var line := 16384 * 16
	for from in range(0, wide.size(), line):
		var piece := wide.slice(from, mini(from + line, wide.size()))
		var one := Image.create_from_data(piece.size() / 16, 1, false, Image.FORMAT_RGBAF, piece)
		one.convert(Image.FORMAT_RGBAH)
		out.append_array(one.get_data())
	return out


func _load(
	from: String, name: String, sizes: Dictionary, format: int, bytes := PackedByteArray()
) -> RID:
	var form := RDTextureFormat.new()
	form.format = format as RenderingDevice.DataFormat
	form.width = sizes[name][0]
	form.height = sizes[name][1]
	form.depth = sizes[name][2]
	if form.depth > 1:
		form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	if bytes.is_empty():
		bytes = FileAccess.get_file_as_bytes(from.path_join(name + ".bin"))
	return _rd.texture_create(form, RDTextureView.new(), [bytes])


## The map of the clouds with its mips.
func _load_mips(from: String, sizes: Dictionary) -> RID:
	var side := int(sizes["clouds"][0])
	var picture := Image.create_from_data(
		side, side, false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(from + "/clouds.bin")
	)
	picture.generate_mipmaps()
	var form := RDTextureFormat.new()
	form.format = LONE
	form.width = side
	form.height = side
	form.mipmaps = picture.get_mipmap_count() + 1
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	return _rd.texture_create(form, RDTextureView.new(), [picture.get_data()])
