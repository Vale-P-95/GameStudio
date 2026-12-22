extends SceneTree
## CI: verifica che ogni modello importato (.glb, .gltf) trovi su disco i file da cui dipende.
##
## Godot estrae le texture dei modelli accanto al file, fuori da git. Se la cache dell'import
## ripristina la scena importata ma non quei file, Godot non reimporta il modello e la scena
## li cerca invano. Il controllo legge le dipendenze dalla scena importata, quindi vale per
## qualunque nome ed estensione.
##
## Uso: godot --headless --path . -s tools/ci/check_extracted.gd [-- --heal]
## Con --heal toglie dalla cache l'import dei modelli incompleti, che il passo di import rifa'.
## Senza, esce con codice 1 se manca qualcosa.

const MODEL_EXTENSIONS: Array[String] = ["glb", "gltf"]


func _init() -> void:
	var heal: bool = OS.get_cmdline_user_args().has("--heal")
	var broken: int = 0
	for model: String in _find_models("res://assets"):
		var scene: String = _imported_path(model)
		if scene.is_empty() or not FileAccess.file_exists(scene):
			continue
		var missing: PackedStringArray = _missing_dependencies(scene)
		if missing.is_empty():
			continue
		broken += 1
		print("%s: mancano %s" % [model, ", ".join(missing)])
		if heal:
			DirAccess.remove_absolute(scene)
			DirAccess.remove_absolute(scene.get_basename() + ".md5")
	if broken == 0:
		print("Texture estratte dai modelli: nessuna mancante.")
	elif heal:
		print("Modelli da reimportare: %d" % broken)
	else:
		printerr(
			(
				(
					"ERRORE CI: %d modelli dipendono da file che non ci sono (vedi elenco sopra). "
					+ "Sono texture estratte dal .glb e non rigenerate dall'import."
				)
				% broken
			)
		)
	quit(1 if broken > 0 and not heal else 0)


func _find_models(dir: String) -> PackedStringArray:
	var found: PackedStringArray = []
	if FileAccess.file_exists(dir.path_join(".gdignore")):
		return found
	for file: String in DirAccess.get_files_at(dir):
		if MODEL_EXTENSIONS.has(file.get_extension().to_lower()):
			found.append(dir.path_join(file))
	for sub: String in DirAccess.get_directories_at(dir):
		found.append_array(_find_models(dir.path_join(sub)))
	return found


func _imported_path(model: String) -> String:
	var config: ConfigFile = ConfigFile.new()
	if config.load(model + ".import") != OK:
		return ""
	return config.get_value("remap", "path", "")


func _missing_dependencies(scene: String) -> PackedStringArray:
	var missing: PackedStringArray = []
	for dependency: String in ResourceLoader.get_dependencies(scene):
		# Formato "uid://...::Tipo::res://percorso" oppure solo il percorso.
		var path: String = dependency.get_slice("::", dependency.get_slice_count("::") - 1)
		if path.begins_with("res://") and not FileAccess.file_exists(path):
			missing.append(path)
	return missing
