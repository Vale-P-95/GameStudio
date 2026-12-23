@tool
class_name VramTextures
extends RefCounted
## Which textures of the 3D world must be compressed in video memory, and how.
##
## The textures that come out of the .glb models are not in git and get the engine's default:
## lossless, four bytes a pixel. With all of them Stillmere filled more than 6 GB and ran at a
## quarter of its frame rate on the reference card. BC7 takes one byte a pixel.

## Only the art of the 3D world. The UI stays lossless, and the pictures read as data
## (`get_image()`, under src/) must not be touched.
const ROOTS: Array[String] = ["res://assets/art/"]
const VRAM := 2


## Writes the settings in the `.import` file of a picture. True when something changed and
## the picture has to be imported again.
static func fix(import_file: String) -> bool:
	var config := ConfigFile.new()
	if config.load(import_file) != OK:
		return false
	if config.get_value("remap", "importer", "") != "texture":
		return false
	if int(config.get_value("params", "compress/mode", 0)) != 0:
		return false
	config.set_value("params", "compress/mode", VRAM)
	config.set_value("params", "compress/high_quality", true)
	config.set_value("params", "mipmaps/generate", true)
	config.set_value("params", "detect_3d/compress_to", 0)
	return config.save(import_file) == OK


## The pictures under `folder` whose settings have just been changed.
static func fix_folder(folder: String) -> PackedStringArray:
	var changed := PackedStringArray()
	# Folders with .gdignore are not imported: their pictures have no .import file.
	for name in DirAccess.get_files_at(folder):
		if name.ends_with(".import") and fix(folder.path_join(name)):
			changed.append(folder.path_join(name.trim_suffix(".import")))
	for name in DirAccess.get_directories_at(folder):
		changed.append_array(fix_folder(folder.path_join(name)))
	return changed
