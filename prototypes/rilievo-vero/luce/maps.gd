## PROTOTYPE - NOT FOR PRODUCTION
## Loads the maps of a material with the height the right way up: part of the library stores depth
## instead of height, and the normal map tells which (same rule as comune/orizzonte.py).
extends RefCounted

const Banco := preload("res://comune/banco.gd")


## "col", "nr", "or0", "or1" as they are; "h" turned over when it holds depth.
static func texture(material: String, kind: String) -> ImageTexture:
	if kind != "h":
		return Banco.texture(material, kind)
	var height := Image.load_from_file(ProjectSettings.globalize_path(Banco.MATERIALS + material + "_h.png"))
	height.convert(Image.FORMAT_R8)
	var bytes := height.get_data()
	if _holds_depth(material, bytes, height.get_width()):
		for i in bytes.size():
			bytes[i] = 255 - bytes[i]
	height = Image.create_from_data(height.get_width(), height.get_height(), false, Image.FORMAT_R8, bytes)
	height.generate_mipmaps()
	return ImageTexture.create_from_image(height)


static func _holds_depth(material: String, h: PackedByteArray, size: int) -> bool:
	var normal := Image.load_from_file(ProjectSettings.globalize_path(Banco.MATERIALS + material + "_nr.png"))
	normal.resize(size, size, Image.INTERPOLATE_BILINEAR)
	var agree := 0.0
	for y in range(1, size - 1, 5):
		for x in range(1, size - 1, 5):
			var n := normal.get_pixel(x, y)
			var i := y * size + x
			agree -= (h[i + 1] - h[i - 1]) * (n.r - 0.5)
			agree += (h[i + size] - h[i - size]) * (n.g - 0.5)
	return agree < 0.0
