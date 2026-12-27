## PROTOTYPE - NOT FOR PRODUCTION
## Reference pictures of the valley, in out/riferimento/:
## `./scatto.sh riferimento/scatta.gd -- bosco casa valle muro [passi=512] [aria=res://x.glslinc]`
## `[uscita=res://out/riferimento] [fotogrammi=1] [avanza=0.0]` (metres to the right, each frame).
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Reference := preload("res://riferimento/riferimento.gd")


func _initialize() -> void:
	var views: Array[String] = []
	var said := {
		"passi": "512",
		"aria": "",
		"uscita": "res://out/riferimento",
		"fotogrammi": "1",
		"avanza": "0"
	}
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
		views = ["bosco", "casa", "valle", "muro"]
	var land := Valle.build(root)
	var truth := Reference.new()
	truth.attach(land)
	truth.steps = int(said.passi)
	if said.aria != "":
		truth.air = FileAccess.get_file_as_string(said.aria)
	var many := int(said.fotogrammi)
	for view in views:
		Valle.look(land, view)
		for i in many:
			if i > 0:
				(land.camera as Camera3D).translate_object_local(Vector3(float(said.avanza), 0, 0))
			truth.restart()
			var began := Time.get_ticks_msec()
			while not truth.finished:
				await RenderingServer.frame_post_draw
			if truth.problem != "":
				quit(1)
				return
			var path := "%s/%s" % [said.uscita, view if many == 1 else "%s_%03d" % [view, i]]
			truth.save(path)
			await Valle.shoot(root, path + ".png", 2)
			print("%s: %.1f s" % [path, (Time.get_ticks_msec() - began) / 1000.0])
	truth.detach()
	await RenderingServer.frame_post_draw
	quit()
