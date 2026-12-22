## Scatti delle creature nel mondo di gioco vero: luce, cielo e camera in terza persona del giocatore (Wren accanto).
##
## Uso: godot --path . res://tools/godot/creature_ingame_shots.tscn -- <out_dir> <cedar_deep|stillmere> <id> [<id>...]
## Per ogni creatura scrive <id>_gioco.png (camera del giocatore, creatura davanti a Wren) e <id>_volto.png (primo piano).
## Opzioni di diagnosi dopo gli id: --senza-ombre-sole, --senza-cast, --senza-ssao, --cull-back, --suffisso=<s>.
extends Node

const WORLDS := {
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
}


## Creature la cui testa e' girata rispetto al corpo nella mesh (gradi attorno all'alto, verso +X del modello).
const YAW_TESTA := {"basajaun": 35.0}

## Creature con qualcosa sopra la testa (coda, ali): quota degli occhi in frazione dell'altezza, al posto dell'88%.
const QUOTA_VOLTO := {"manticora": 0.6}

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var world: Node3D = load(WORLDS[args[1]]).instantiate()
	world.set("with_player", true)
	world.set("show_poi_labels", false)
	add_child(world)
	for i in 3:
		await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).visible = false  # niente HUD sugli scatti
	for i in 30:
		await get_tree().process_frame
	for node in get_tree().root.find_children("*", "Control", true, false):
		(node as Control).visible = false  # HUD, schermate e dissolvenze
	await get_tree().process_frame
	var player: Node3D = world.get("player")
	player.process_mode = Node.PROCESS_MODE_DISABLED
	for mi in player.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.get_aabb().size.y > 3.0:
			print("nascosto ", m.name)
			m.visible = false  # marcatori di gioco alti (colonna di luce), non fanno parte di Wren
	var game_cam := get_viewport().get_camera_3d()
	var fwd := -game_cam.global_basis.z
	fwd.y = 0.0
	fwd = fwd.normalized()
	var right := fwd.cross(Vector3.UP)
	# un po' fuori dal punto di partenza (li' c'e' il palo del segnavia)
	player.global_position += right * 6.0 + fwd * 4.0
	var opts: Array[String] = []
	var ids: Array[String] = []
	for a: String in args.slice(2):
		if a.begins_with("--"):
			opts.append(a)
		else:
			ids.append(a)
	var suffix := ""
	for o: String in opts:
		if o.begins_with("--suffisso="):
			suffix = o.trim_prefix("--suffisso=")
	if "--senza-ombre-sole" in opts:
		for l in world.find_children("*", "DirectionalLight3D", true, false):
			(l as DirectionalLight3D).shadow_enabled = false
	if "--senza-lod" in opts:
		get_viewport().mesh_lod_threshold = 0.0  # niente LOD automatici di Godot: sempre la mesh piena
	if "--senza-ssao" in opts:
		for we in world.find_children("*", "WorldEnvironment", true, false):
			var env := (we as WorldEnvironment).environment
			env.ssao_enabled = false
			env.ssil_enabled = false
	for l in world.find_children("*", "DirectionalLight3D", true, false):
		var dl := l as DirectionalLight3D
		print("luce ", dl.name, " ombre ", dl.shadow_enabled, " bias ", dl.shadow_bias, " normal_bias ", dl.shadow_normal_bias, " blur ", dl.shadow_blur, " max_dist ", dl.directional_shadow_max_distance, " mode ", dl.directional_shadow_mode)
	for id: String in ids:
		var creature: Node3D = load("res://assets/art/creatures/%s/%s.glb" % [id, id]).instantiate()
		world.add_child(creature)
		for mi in creature.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			if "--senza-cast" in opts:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if "--senza-ao" in opts:
				for si in m.mesh.get_surface_count():
					var mat_ao := m.mesh.surface_get_material(si) as BaseMaterial3D
					if mat_ao:
						print("ao ", mat_ao.resource_name, " ", mat_ao.ao_enabled, " ", mat_ao.ao_light_affect, " uv2 ", mat_ao.ao_on_uv2)
						mat_ao.ao_enabled = false
						if "--senza-normali" in opts:
							mat_ao.normal_enabled = false
			if "--cull-back" in opts:
				for si in m.mesh.get_surface_count():
					var mat := m.mesh.surface_get_material(si) as BaseMaterial3D
					if mat:
						print("materiale ", mat.resource_name, " cull ", mat.cull_mode, " transp ", mat.transparency)
						mat.cull_mode = BaseMaterial3D.CULL_BACK
		var box := _aabb(creature)
		var size := maxf(box.size.x, maxf(box.size.y, box.size.z))
		var pos := player.global_position + fwd * (1.8 + size * 0.6) + right * (0.5 + size * 0.3)
		pos.y = world.call("height_at", pos.x, pos.z)
		creature.global_position = pos
		var pp := player.global_position
		pp.y = world.call("height_at", pp.x, pp.z)
		player.global_position = pp
		# camera in terza persona come quella di gioco: dietro e sopra Wren, inquadra Wren e la creatura
		var mid := (pp + pos) * 0.5 + Vector3.UP * (0.8 + box.size.y * 0.3)
		game_cam = Camera3D.new()
		game_cam.fov = 70.0
		world.add_child(game_cam)
		game_cam.global_position = pp - fwd * (2.6 + size * 0.45) + Vector3.UP * (1.5 + size * 0.2) + right * 0.9
		game_cam.global_position.y = maxf(game_cam.global_position.y, world.call("height_at", game_cam.global_position.x, game_cam.global_position.z) + 1.5)
		game_cam.look_at(mid, Vector3.UP)
		creature.look_at(Vector3(player.global_position.x, pos.y, player.global_position.z), Vector3.UP, true)
		var yaw_testa: float = deg_to_rad(YAW_TESTA.get(id, 0.0))
		creature.rotate_y(-yaw_testa)  # la testa girata rispetto al corpo guarda il giocatore
		game_cam.current = true
		for i in 20:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s_gioco%s.png" % [out_dir, id, suffix])
		# primo piano: testa = parte alta della sagoma, davanti al muso (+Z locale della creatura)
		box = _aabb(creature)
		var face_dir := creature.global_basis.z.rotated(Vector3.UP, yaw_testa).normalized()
		# mira agli occhi: gli oggetti occhio se ci sono, se no il 90% dell'altezza
		var eye := Vector3.ZERO
		var n_eyes := 0
		for mi in creature.find_children("*", "MeshInstance3D", true, false):
			if (mi as MeshInstance3D).name.contains("Occhio"):
				var eb := (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
				eye += eb.position + eb.size * 0.5
				n_eyes += 1
		var fr: Vector3
		if n_eyes > 0 and id != "cuero":  # il cuero ha gli occhi sul dorso: si inquadra il bordo davanti
			eye /= n_eyes
			fr = eye
		else:
			var q: float = QUOTA_VOLTO.get(id, 0.88)
			fr = _front_point(creature, face_dir, box.position.y + box.size.y * (q + 0.02))
			fr.y = box.position.y + box.size.y * q
		var cam := Camera3D.new()
		cam.fov = 30.0
		world.add_child(cam)
		var dist := clampf(box.size.y * 0.6, 1.0, 3.5)
		cam.global_position = fr + face_dir * dist + Vector3.UP * 0.03
		cam.look_at(fr - Vector3.UP * dist * 0.04, Vector3.UP)
		cam.current = true
		for i in 12:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s_volto%s.png" % [out_dir, id, suffix])
		print("saved ", id)
		cam.queue_free()
		game_cam.queue_free()
		creature.queue_free()
		await get_tree().process_frame
	get_tree().quit()


func _aabb(root: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var b := m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


## Punto piu' avanzato della testa (verso face_dir) nella fascia alta della sagoma.
func _front_point(root: Node3D, face_dir: Vector3, y: float) -> Vector3:
	var best := Vector3.ZERO
	var best_d := -INF
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.name.contains("Occhio"):
			continue
		var arr := m.mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		for i in range(0, verts.size(), 7):
			var p := m.global_transform * verts[i]
			if absf(p.y - y) > 0.25:
				continue
			var d := p.dot(face_dir)
			if d > best_d:
				best_d = d
				best = p
	return best
