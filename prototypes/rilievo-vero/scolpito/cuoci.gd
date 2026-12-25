## PROTOTYPE - NOT FOR PRODUCTION
## Turns the .bin pieces into .res meshes that Godot loads without import, and prints their weight.
## Usage: <godot> --path . --headless -s res://scolpito/cuoci.gd
extends SceneTree

const Carved := preload("res://scolpito/carved_mesh.gd")
const DIR := "res://scolpito/cotto/"


func _init() -> void:
	for file in DirAccess.get_files_at(DIR):
		if not file.ends_with(".bin"):
			continue
		var piece := Carved.read(DIR + file)
		var base := DIR + file.get_basename()
		ResourceSaver.save(piece.mesh, base + ".res", ResourceSaver.FLAG_COMPRESS)
		ResourceSaver.save(piece.shadow, base + "_ombra.res", ResourceSaver.FLAG_COMPRESS)
		var w := Carved.weigh(piece.mesh)
		var s := Carved.weigh(piece.shadow)
		print("%-22s vertex %7d B, index %s B, total %.2f MB, shadow %.2f MB (%d triangles), .res %.2f MB" % [
			file.get_basename(), w.vertex, w.index, w.total / 1e6, s.total / 1e6,
			piece.shadow.surface_get_array_index_len(0) / 3, FileAccess.get_file_as_bytes(base + ".res").size() / 1e6])
	quit()
