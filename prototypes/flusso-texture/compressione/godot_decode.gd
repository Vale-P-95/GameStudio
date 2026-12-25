# PROTOTYPE - NOT FOR PRODUCTION
## Times, on one thread, what Godot does to read a map: zstd blocks against today's lossless WebP.
## Usage: ... --headless -s res://godot_decode.gd -- <folder of disk.py>
extends SceneTree

const RAW := {"bc7": 4194304, "bc5": 4194304, "bc1": 2097152}
const TURNS := 5


func _init() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	for file in DirAccess.get_files_at(folder):
		var data := FileAccess.get_file_as_bytes(folder.path_join(file))
		var best := 1 << 60
		if file.ends_with(".zst"):
			var size: int = RAW[file.split("_")[1]]
			for turn in TURNS:
				var start := Time.get_ticks_usec()
				var raw := data.decompress(size, FileAccess.COMPRESSION_ZSTD)
				best = mini(best, Time.get_ticks_usec() - start)
				assert(raw.size() == size)
			print("%s %d bytes %.2f ms %.0f MB/s" % [file, data.size(), best / 1000.0, float(size) / best])
		elif file.ends_with(".webp"):
			for turn in TURNS:
				var image := Image.new()
				var start := Time.get_ticks_usec()
				image.load_webp_from_buffer(data)
				best = mini(best, Time.get_ticks_usec() - start)
			print("%s %d bytes %.2f ms" % [file, data.size(), best / 1000.0])
	quit(0)
