extends SceneTree
## Compila ogni shader di `res://assets/art/shaders/` e stampa gli errori.
## Uso: godot --headless --path . --script res://tools/art/compile_shaders.gd 2>&1 | grep -E "SHADER ERROR|failed"
## Nessun output di errore = superato. Il renderer headless non prova il driver della GPU.

const SHADER_DIR: String = "res://assets/art/shaders/"


func _initialize() -> void:
	var count: int = 0
	for file: String in DirAccess.get_files_at(SHADER_DIR):
		if file.get_extension() != "gdshader":
			continue
		print("compiling ", SHADER_DIR + file)
		var shader: Shader = load(SHADER_DIR + file) as Shader
		shader.get_shader_uniform_list()  # forza la compilazione: load() da solo è pigro
		count += 1
	print("Compiled %d shaders" % count)
	quit(0)
