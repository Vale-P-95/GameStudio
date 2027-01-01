extends GdUnitTestSuite
## The surfaces that share superficie_porto.gdshader: a model asks for them by name, and a texture
## that does not load would leave the piece white without an error.

const FOLDER := "res://assets/art/environments/narrows_porto/"
const SHADER := FOLDER + "superficie_porto.gdshader"


func _shared_surfaces() -> Dictionary[String, ShaderMaterial]:
	var found: Dictionary[String, ShaderMaterial] = {}
	for file: String in DirAccess.get_files_at(FOLDER):
		if (
			file.ends_with(".tres")
			and FileAccess.get_file_as_string(FOLDER + file).contains(SHADER)
		):
			found[file.get_basename()] = load(FOLDER + file) as ShaderMaterial
	return found


func test_every_surface_has_its_textures() -> void:
	var surfaces := _shared_surfaces()
	assert_int(surfaces.size()).is_greater_equal(29)
	for surface: String in surfaces:
		for map: String in ["ca", "nr", "grana", "segni"]:
			(
				assert_object(surfaces[surface].get_shader_parameter(map))
				. override_failure_message("%s: manca %s" % [surface, map])
				. is_not_null()
			)


func test_every_parameter_exists_in_the_shader() -> void:
	var known: Array[String] = []
	for uniform: Dictionary in (load(SHADER) as Shader).get_shader_uniform_list():
		known.append(uniform["name"])
	assert_array(known).contains(["ca", "nr", "marea"])
	for surface: String in _shared_surfaces():
		for line: String in FileAccess.get_file_as_string(FOLDER + surface + ".tres").split("\n"):
			if line.begins_with("shader_parameter/"):
				assert_array(known).contains([line.get_slice("/", 1).get_slice(" ", 0)])
