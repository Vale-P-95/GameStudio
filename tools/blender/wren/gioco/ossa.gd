extends SceneTree
## Scrive, per ogni posa di prova, matrici di pelle delle ossa e valori delle forme correttive.
## godot --headless --path <cartella> -s ossa.gd -- <modello.glb> <correttive.json> <uscita.json>
const POSE := {"anca_45+0": [45, 0], "anca_90+0": [90, 0], "anca_115+0": [115, 0], "anca_0+40": [0, 40], "anca_-25+0": [-25, 0], "anca_60+35": [60, 35], "riposo": [0, 0]}


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	d.append_from_file(a[0], s)
	var w := d.generate_scene(s)
	root.add_child(w)
	await process_frame
	var sk: Skeleton3D = w.find_children("*", "Skeleton3D", true, false)[0]
	LimbHelpers.attach(sk)
	LimbCorrectives.attach(sk, JSON.parse_string(FileAccess.get_file_as_string(a[1])))
	var fuori := {}
	var ora := {}
	sk.skeleton_updated.connect(func() -> void:
		for i in sk.get_bone_count():
			var t := sk.get_bone_global_pose(i) * sk.get_bone_global_rest(i).affine_inverse()
			ora[sk.get_bone_name(i)] = [t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
	for n: String in POSE:
		sk.reset_bone_poses()
		for lato in [1, -1]:
			var i := sk.find_bone("DEF-thigh" + (".L" if lato == 1 else ".R"))
			var g := sk.get_bone_global_rest(i).basis.get_rotation_quaternion()
			var r := Quaternion(Vector3.BACK, deg_to_rad(POSE[n][1] * lato)) * Quaternion(Vector3.RIGHT, deg_to_rad(-POSE[n][0]))
			sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion() * (g.inverse() * r * g))
		for i in 3:
			await process_frame
		var f := {}
		for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			for i in m.get_blend_shape_count():
				f[String(m.mesh.get_blend_shape_name(i))] = m.get_blend_shape_value(i)
		fuori[n] = {"ossa": ora.duplicate(), "forme": f}
	# braccia: le stesse direzioni su cui sono nate le forme della spalla (a riposo la prima)
	var zone: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1]))["zones"]
	for z: Dictionary in zone:
		if z["zone"] != "spalla":
			continue
		for k in (z["shapes"] as Array).size():
			sk.reset_bone_poses()
			for lato: int in [1, -1]:
				var i := sk.find_bone("DEF-upper_arm" + (".L" if lato == 1 else ".R"))
				var g := sk.get_bone_global_rest(i).basis.get_rotation_quaternion()
				var da := Vector3(z["along"][0] * lato, z["along"][1], z["along"][2]).normalized()
				var c: Array = z["centres"][k + (z["centres"] as Array).size() - (z["shapes"] as Array).size()]
				var r := Quaternion(da, Vector3(c[0] * lato, c[1], c[2]).normalized())
				sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion() * (g.inverse() * r * g))
			for i in 3:
				await process_frame
			var f := {}
			for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
				for i in m.get_blend_shape_count():
					f[String(m.mesh.get_blend_shape_name(i))] = m.get_blend_shape_value(i)
			fuori[String(z["shapes"][k]).trim_prefix("cor_")] = {"ossa": ora.duplicate(), "forme": f}
	FileAccess.open(a[2], FileAccess.WRITE).store_string(JSON.stringify(fuori))
	quit()
