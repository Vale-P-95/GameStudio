# PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the air while something moves, for metro/moto.py and metro/grana.py, in
## out/aria/moto_<view>_<what>[_<way>][_<tag>]/.
## ./scatto.sh aria/moto.gd -- q0|q1|q2|nuda|ferme|vero [way=cammina] [view=muro] [from=0] [to=24]
## [every=1] [seed=0] [settle=64] [tag=name] [zoom=4] [any setting=number]
## `way` = cammina (0.12 m and 0.25 degrees a frame: a run at 60 frames a second), corsa (twice as
## much, mostly ahead), gira (2 degrees a frame), taglio (another place at frame 8), fermo (camera
## still, the fog flows). `ferme` = the same cameras, each with the history left to settle; `vero` =
## the same cameras seen by the judge (both slow: use from and to, or every). --fermi of moto.py
## takes either. `seed` starts from another noise.
extends SceneTree

const Scena := preload("scena.gd")
const SETTLE := 10
const TRUTH_STEPS := 256


func _initialize() -> void:
	var what := "q0"
	var say := {
		"view": "muro",
		"way": "cammina",
		"from": "0",
		"to": "24",
		"every": "1",
		"seed": "0",
		"settle": "64",
		"tag": "",
		"zoom": "1",
	}
	var extra := {}
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair.size() == 2 and say.has(pair[0]):
			say[pair[0]] = pair[1]
		elif pair.size() == 2:
			extra[StringName(pair[0])] = pair[1].to_float()
		else:
			what = arg
	var scene := Scena.new(root, say.view)
	var alone := what in ["ferme", "vero"]
	scene.hang(
		int(what.trim_prefix("q")) if what.begins_with("q") else 0,
		TRUTH_STEPS if what == "vero" else 0
	)
	scene.look(say.view, extra)
	await RenderingServer.frame_post_draw
	scene.paint_sky()
	if what == "nuda":
		scene.air.show(false)
	var camera: Camera3D = scene.land.camera
	if say.zoom != "1":
		_look_closer(camera, say.zoom.to_float())
	var home := camera.transform
	var start := scene.air.settings.time
	var out := "res://out/aria/moto_%s_%s" % [say.view, what]
	if say.way != "cammina":
		out += "_" + say.way
	if say.zoom != "1":
		out += "_x" + say.zoom
	if say.tag != "":
		out += "_" + say.tag
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	scene.air.set("_frame", int(say.seed) * 977)
	# What is on the screen before the walk has settled too.
	var from := int(say.from)
	for i in range(0 if alone else -SETTLE, int(say.to)):
		var at := maxi(i, 0)
		camera.transform = _place(say.way, home, at)
		if say.way == "fermo" and i > 0:
			scene.step(1.0 / 30.0)
		scene.air.settings.time = start + at / 30.0
		var wanted: bool = i >= from and (i - from) % int(say.every) == 0
		if alone and not wanted:
			continue
		if alone:
			scene.air.cut()
			for k in int(say.settle) if what == "ferme" else 1:
				await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		if wanted:
			root.get_texture().get_image().save_png(out + "/%03d.png" % i)
	await scene.close()
	quit()


## A cut-out of a picture `zoom` times as wide, point for point: 640x360 with zoom=4 is a piece of
## QHD. Turned toward the shafts at the top right of `muro`.
func _look_closer(camera: Camera3D, zoom: float) -> void:
	var tall := tan(deg_to_rad(camera.fov * 0.5))
	var aim := Vector3(0.55 * tall * 16.0 / 9.0, 0.25 * tall, -1.0)
	camera.transform = camera.transform * Transform3D(Basis.looking_at(aim), Vector3.ZERO)
	camera.fov = rad_to_deg(2.0 * atan(tall / zoom))


## Where the camera is at a frame.
func _place(way: String, home: Transform3D, at: int) -> Transform3D:
	var step := Vector3(0.12, 0.0, -0.05)
	var turn := -0.25
	match way:
		"corsa":
			step = Vector3(0.1, 0.0, -0.22)
		"gira":
			step = Vector3.ZERO
			turn = 2.0
		"taglio":
			step = Vector3.ZERO if at < 8 else Vector3(0.12, 0.0, -0.05)
			turn = 0.0 if at < 8 else 0.25
			if at >= 8:
				home = home.translated_local(Vector3(4.0, 0.5, -3.0))
				home = home.rotated_local(Vector3.UP, 0.7)
		"fermo":
			return home
	var there := home.translated_local(step * at)
	there.basis = Basis(Vector3.UP, deg_to_rad(turn * at)) * there.basis
	return there
