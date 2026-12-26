extends SceneTree
## Every ground layer of a land must have one size: Terrain3D keeps them in one array and shows a
## checkerboard when they differ. The unit test sees the textures already shrunk by the CI, where
## 1536 and 2048 become the same: this reads the painted files, before any import.
## godot --headless --path . -s tools/ci/check_ground_sizes.gd [-- folder]

const GROUND := "res://assets/art/environments/ground"
const KINDS: Array[String] = ["albedo_height", "normal_rough"]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var root := GROUND if args.is_empty() else args[0]
	var seen := 0
	var wrong := 0
	for land in DirAccess.get_directories_at(root):
		var table := root.path_join(land).path_join("ground.json")
		if not FileAccess.file_exists(table):
			continue
		seen += 1
		var sizes := {}
		var layers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(table))
		for layer: String in layers:
			for kind in KINDS:
				var file := "%s_%s.webp" % [layer, kind]
				var size := _webp_size(root.path_join(land).path_join(file))
				if not sizes.has(size):
					sizes[size] = []
				sizes[size].append(file)
		if sizes.size() != 1 or sizes.has(Vector2i.ZERO):
			wrong += 1
			print(
				"::error::Strati di terreno di misura diversa o illeggibili, %s: %s" % [land, sizes]
			)
	print("check_ground_sizes: %d terre, %d con strati di misura diversa" % [seen, wrong])
	quit(1 if wrong > 0 or seen == 0 else 0)


## Width and height from the header alone; zero when the file is not a webp (an LFS pointer).
func _webp_size(path: String) -> Vector2i:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return Vector2i.ZERO
	var head := file.get_buffer(30)
	if head.size() < 30 or head.slice(8, 12).get_string_from_ascii() != "WEBP":
		return Vector2i.ZERO
	match head.slice(12, 16).get_string_from_ascii():
		"VP8X":
			var wide := head.decode_u16(24) | head[26] << 16
			var high := head.decode_u16(27) | head[29] << 16
			return Vector2i(wide + 1, high + 1)
		"VP8L":
			var bits := head.decode_u32(21)
			return Vector2i((bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1)
	return Vector2i(head.decode_u16(26) & 0x3FFF, head.decode_u16(28) & 0x3FFF)
