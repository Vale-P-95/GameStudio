## Scatti delle creature nel mondo di gioco vero: luce, cielo e camera in terza persona del giocatore (Wren accanto).
##
## Uso: godot --path . res://tools/godot/creature_ingame_shots.tscn -- <out_dir> <cedar_deep|stillmere> <id> [<id>...]
## Per ogni creatura scrive <id>_gioco.png (camera del giocatore, creatura davanti a Wren) e <id>_volto.png (primo piano).
extends Node

const WORLDS := {
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
}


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
	for id: String in args.slice(2):
		var creature: Node3D = load("res://assets/art/creatures/%s/%s.glb" % [id, id]).instantiate()
		world.add_child(creature)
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
		game_cam.current = true
		for i in 20:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s_gioco.png" % [out_dir, id])
		# primo piano: testa = parte alta della sagoma, davanti al muso (+Z locale della creatura)
		box = _aabb(creature)
		var face_dir := creature.global_basis.z.normalized()
		var head := box.position + box.size * 0.5
		head.y = box.position.y + box.size.y * 0.9
		var fr := _front_point(creature, face_dir, head.y)
		var cam := Camera3D.new()
		cam.fov = 30.0
		world.add_child(cam)
		var dist := clampf(box.size.y * 0.7, 1.1, 4.0)
		cam.global_position = fr + face_dir * dist + Vector3.UP * 0.05
		cam.look_at(fr - face_dir * 0.1 + Vector3.UP * box.size.y * 0.03, Vector3.UP)
		cam.current = true
		for i in 12:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s_volto.png" % [out_dir, id])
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
