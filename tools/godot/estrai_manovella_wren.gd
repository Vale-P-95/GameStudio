## Writes the approved crank movement of the old body as turns and places in the world, for
## tools/blender/wren/anima/manovella.py.
## godot --headless --path . -s res://tools/godot/estrai_manovella_wren.gd -- uscita.json
extends SceneTree


func _initialize() -> void:
	var body := (
		(load("res://assets/art/3d/characters/wren/char_wren_v01.glb") as PackedScene).instantiate()
	)
	root.add_child(body)
	await process_frame
	var sk := body.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var clip := load("res://src/resources/player/turn_crank.res") as Animation
	var n := 160
	var out := {"n": n, "len": clip.length, "ossa": {}, "posti": {}, "riposo": {}}
	for b in sk.get_bone_count():
		var name := sk.get_bone_name(b)
		var p := sk.get_bone_global_rest(b).origin
		out.riposo[name] = [p.x, p.y, p.z]
	for i in n:
		sk.reset_bone_poses()
		for t in clip.get_track_count():
			var b := sk.find_bone(String(clip.track_get_path(t).get_concatenated_subnames()))
			if b < 0:
				continue
			var at := clip.length * i / n
			if clip.track_get_type(t) == Animation.TYPE_ROTATION_3D:
				sk.set_bone_pose_rotation(b, clip.rotation_track_interpolate(t, at))
			elif clip.track_get_type(t) == Animation.TYPE_POSITION_3D:
				sk.set_bone_pose_position(b, clip.position_track_interpolate(t, at))
		for b in sk.get_bone_count():
			var name := sk.get_bone_name(b)
			if not name.begins_with("DEF-") or "f_" in name or "thumb" in name:
				continue
			var g := sk.get_bone_global_pose(b)
			var q := (
				(
					g.basis.orthonormalized()
					* sk.get_bone_global_rest(b).basis.orthonormalized().inverse()
				)
				. get_rotation_quaternion()
			)
			if not out.ossa.has(name):
				out.ossa[name] = []
				out.posti[name] = []
			out.ossa[name].append([q.w, q.x, q.y, q.z])
			out.posti[name].append([g.origin.x, g.origin.y, g.origin.z])
	FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE).store_string(
		JSON.stringify(out)
	)
	print("ok ", out.ossa.keys())
	quit()
