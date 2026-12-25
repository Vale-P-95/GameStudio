# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Rewrites the 42 textures of `livelli/` (.ctex) as Godot 4.8 streamed textures (.stex): same bytes, other header.
##
## In a real project the editor does this by importing the source again as "Texture2D Streamed".

const SOURCE := "/tmp/flusso-livelli"
const TARGET := "/tmp/flusso-48"
const CTEX_HEADER := 52


func _init() -> void:
	DirAccess.make_dir_recursive_absolute(TARGET)
	for name: String in DirAccess.get_files_at(SOURCE):
		if name.get_extension() == "ctex":
			_convert(SOURCE.path_join(name), TARGET.path_join(name.get_basename() + ".stex"))
	quit()


func _convert(from: String, to: String) -> void:
	var bytes := FileAccess.get_file_as_bytes(from)
	var width := bytes.decode_u16(40)
	var height := bytes.decode_u16(42)
	var mipmaps := bytes.decode_u32(44)
	var format := bytes.decode_u32(48)
	var data := bytes.slice(CTEX_HEADER)
	var block := 8 if format in [Image.FORMAT_DXT1, Image.FORMAT_RGTC_R] else 16
	var file := FileAccess.open(to, FileAccess.WRITE)
	file.store_buffer("GSTF".to_ascii_buffer())
	for value: int in [1, width, height, data.size(), format, mipmaps]:
		file.store_32(value)
	var offset := 0
	for level: int in mipmaps + 1:
		var size := ceili(maxi(width >> level, 1) / 4.0) * ceili(maxi(height >> level, 1) / 4.0) * block
		file.store_32(offset)
		file.store_32(size)
		offset += size
	assert(offset == data.size())
	for value: int in [0, 0, 0, 0]:  # flags, two level limits (0 = project settings), reserved
		file.store_32(value)
	file.store_buffer(data)
