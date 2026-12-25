## PROTOTYPE - NOT FOR PRODUCTION
## The same views without any air, with the land as it is now, in out/riferimento/nuda/:
## `./scatto.sh riferimento/nuda.gd -- [views] [fotogrammi=1] [avanza=0.0] [uscita=res://...]`.
## The judges in metro/ compare against these; same frames and steps as scatta.gd.
extends SceneTree

const Valle := preload("res://comune/valle.gd")


func _initialize() -> void:
	var views: Array[String] = []
	var said := {"uscita": "res://out/riferimento/nuda", "fotogrammi": "1", "avanza": "0"}
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair.size() == 2 and said.has(pair[0]):
			said[pair[0]] = pair[1]
		elif Valle.VIEWS.has(arg):
			views.append(arg)
		else:
			push_error("unknown word: " + arg)
			quit(1)
			return
	if views.is_empty():
		views.assign(Valle.VIEWS.keys())
	var land := Valle.build(root)
	var many := int(said.fotogrammi)
	for view in views:
		Valle.look(land, view)
		for i in many:
			if i > 0:
				(land.camera as Camera3D).translate_object_local(Vector3(float(said.avanza), 0, 0))
			var name := view if many == 1 else "%s_%03d" % [view, i]
			await Valle.shoot(root, "%s/%s.png" % [said.uscita, name], 6)
		print(view)
	quit()
