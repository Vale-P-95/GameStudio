## PROTOTYPE - NOT FOR PRODUCTION
## Pictures without and with the air, and short sequences in motion.
## ./scatto.sh volume/shots.gd -- [views...] [size=96] [depth=80] [frames=24] [move=view]
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Scene := preload("air_scene.gd")


func _initialize() -> void:
	var views: Array[String] = []
	var opts := {"size": 96, "depth": 80, "frames": 24, "move": "", "bare": 1, "tag": "", "sunonly": 0}
	for arg in OS.get_cmdline_user_args():
		if "=" in arg:
			var pair := arg.split("=")
			opts[pair[0]] = pair[1] if pair[0] in ["move", "tag"] else int(pair[1])
		else:
			views.append(arg)
	var land := Valle.build(root, views[0] if not views.is_empty() else "valle")
	var out: String = "res://volume/out/"
	if opts.bare == 1:
		for view in views:
			Valle.look(land, view)
			await Valle.shoot(root, out + "%s_nuda.png" % view, 5)
	RenderingServer.environment_set_volumetric_fog_volume_size(opts.size, opts.depth)
	var air := Scene.add_air(land)
	air.size = opts.size
	air.depth = opts.depth
	if opts.sunonly == 1:
		air.sky_radiance = Vector3.ZERO
	RenderingServer.environment_set_volumetric_fog_volume_size(opts.size, opts.depth)
	for view in views:
		Valle.look(land, view)
		var t0 := Time.get_ticks_msec()
		await Valle.shoot(root, out + "%s_aria%s.png" % [view, opts.tag], opts.frames)
		print(view, " ", (Time.get_ticks_msec() - t0) / opts.frames, " ms/frame ", air.counts())
	if opts.move != "":
		await _moving(land, air, opts.move, out)
	quit()


## The camera slides and turns, a plank swings in front of the sun side of the house: trails and
## flicker would show here.
func _moving(land: Dictionary, air: Scene.Volume, view: String, out: String) -> void:
	Valle.look(land, view)
	var camera: Camera3D = land.camera
	var start := camera.transform
	var plank := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.15, 2.4, 0.7)
	plank.mesh = mesh
	root.add_child(plank)
	for i in 20:
		await RenderingServer.frame_post_draw
	for i in 48:
		var t := i / 47.0
		air.inputs.set("seconds", i / 60.0)
		plank.position = Vector3(4.9, Valle.height(0.0, 0.0) + 2.1, lerpf(0.2, 2.9, t))
		var shift := start.basis.x * (1.2 * sin(t * PI))
		camera.transform = Transform3D(
			Basis(Vector3.UP, 0.18 * sin(t * TAU)) * start.basis, start.origin + shift
		)
		await RenderingServer.frame_post_draw
		if i % 4 == 3:
			root.get_texture().get_image().save_png(out + "move_%s_%02d.png" % [view, i])
