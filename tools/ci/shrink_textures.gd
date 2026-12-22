extends SceneTree
## CI only: shrinks the textures Godot extracts from .glb files (*_T_*.png or
## *_T_*.webp), so that the
## import cache stays small. Tests do not look at texture resolution.
## Usage: godot --headless --path . -s tools/ci/shrink_textures.gd -- <max side>


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var limit := int(args[0]) if not args.is_empty() else 512
	var count := _shrink("res://assets", limit)
	print("shrink_textures: %d file ridotti a %d px" % [count, limit])
	quit(0)


func _shrink(path: String, limit: int) -> int:
	var count := 0
	for sub in DirAccess.get_directories_at(path):
		count += _shrink(path.path_join(sub), limit)
	for file in DirAccess.get_files_at(path):
		if not (file.contains("_T_") and file.get_extension() in ["png", "webp"]):
			continue
		var full := ProjectSettings.globalize_path(path.path_join(file))
		var image := Image.load_from_file(full)
		if image == null or maxi(image.get_width(), image.get_height()) <= limit:
			continue
		var scale := float(limit) / maxi(image.get_width(), image.get_height())
		var width := maxi(1, roundi(image.get_width() * scale))
		var height := maxi(1, roundi(image.get_height() * scale))
		image.resize(width, height, Image.INTERPOLATE_BILINEAR)
		if file.get_extension() == "webp":
			image.save_webp(full)
		else:
			image.save_png(full)
		count += 1
	return count
