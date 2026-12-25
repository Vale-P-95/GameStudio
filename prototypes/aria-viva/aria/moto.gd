# PROTOTYPE - NOT FOR PRODUCTION
## 24 pictures with the camera walking and turning, for metro/moto.py, in out/aria/moto_<what>/.
## ./scatto.sh aria/moto.gd -- q0|q2|nuda|ferme [view=muro] [from=0] [to=24]
## `ferme` = the same cameras, each with the history left to settle (slow: use from and to).
extends SceneTree

const Scena := preload("scena.gd")
const SETTLE := 10


func _initialize() -> void:
	var what := "q0"
	var say := {"view": "muro", "from": "0", "to": "24"}
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair.size() == 2:
			say[pair[0]] = pair[1]
		else:
			what = arg
	var scene := Scena.new(root, say.view)
	scene.hang(2 if what == "q2" else 0)
	scene.look(say.view)
	await RenderingServer.frame_post_draw
	scene.paint_sky()
	if what == "nuda":
		scene.air.show(false)
	var camera: Camera3D = scene.land.camera
	var home := camera.transform
	var start := scene.air.settings.time
	var out := "res://out/aria/moto_%s_%s" % [say.view, what]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	# What is on the screen before the walk has settled too.
	var from := int(say.from)
	for i in range(from if what == "ferme" else -SETTLE, int(say.to)):
		var at := maxi(i, 0)
		camera.transform = home.translated_local(Vector3(at * 0.12, 0, -at * 0.05))
		camera.rotate_y(deg_to_rad(at * -0.25))
		scene.air.settings.time = start + at / 30.0
		if what == "ferme":
			scene.air.cut()
			for k in SETTLE:
				await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		if i >= 0:
			root.get_texture().get_image().save_png(out + "/%03d.png" % i)
	await scene.close()
	quit()
