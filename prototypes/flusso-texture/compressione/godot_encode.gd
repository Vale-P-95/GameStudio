# PROTOTYPE - NOT FOR PRODUCTION
## Compresses PNGs with Godot's own encoders, exactly as the import does, and writes the raw blocks.
## Usage: ... -s res://godot_encode.gd -- <job file>
## Job lines: <png> <bc7|s3tc> <rgb|rgba|rg|r> <out>. BC7 is cvtt (CPU); s3tc is betsy when a
## rendering device exists, etcpak otherwise.
extends SceneTree

const CHANNELS: Dictionary[String, Image.UsedChannels] = {
	"r": Image.USED_CHANNELS_R,
	"rg": Image.USED_CHANNELS_RG,
	"rgb": Image.USED_CHANNELS_RGB,
	"rgba": Image.USED_CHANNELS_RGBA,
}


func _init() -> void:
	var jobs := FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])
	for line in jobs.split("\n", false):
		var job := line.split(" ")
		var image := Image.load_from_file(job[0])
		if image == null:
			continue
		image.convert(Image.FORMAT_RGBA8 if job[2] == "rgba" else Image.FORMAT_RGB8)
		var mode := Image.COMPRESS_BPTC if job[1] == "bc7" else Image.COMPRESS_S3TC
		var start := Time.get_ticks_msec()
		image.compress_from_channels(mode, CHANNELS[job[2]])
		var spent := Time.get_ticks_msec() - start
		var file := FileAccess.open(job[3], FileAccess.WRITE)
		file.store_buffer(image.get_data())
		file.close()
		print("%s format=%d %d bytes %d ms" % [job[3].get_file(), image.get_format(), image.get_data_size(), spent])
	quit(0)
