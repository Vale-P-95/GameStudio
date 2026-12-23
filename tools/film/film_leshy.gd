extends SceneTree
# godot --path . --write-movie C:/x/leshy.avi --fixed-fps 30 --resolution 1600x900 -s res://_film_leshy.gd
var w: Node3D
var cam: Camera3D
var s: Node
var man: Node3D
var f := 0


func q(n: int) -> void:
	for i in n:
		await process_frame
		f += 1
		paused = false
		if not cam.current:
			cam.make_current()


func clear(a: Vector3, b: Vector3) -> bool:
	return s._is_clear(a, b)


func put_wren(at: Vector2, to: Vector2) -> void:
	w.player.global_position = Vector3(at.x, w.height_at(at.x, at.y) + 0.05, at.y)
	w.player.velocity = Vector3.ZERO
	w.player.rotation.y = atan2(to.x - at.x, to.y - at.y) + PI


func trunks(at: Vector2, r: float) -> int:
	var shape := SphereShape3D.new()
	shape.radius = r
	var k := PhysicsShapeQueryParameters3D.new()
	k.shape = shape
	k.collision_mask = 1
	k.transform.origin = Vector3(at.x, w.height_at(at.x, at.y) + r + 1.0, at.y)
	return root.world_3d.direct_space_state.intersect_shape(k, 32).size()


func look(from: Vector3, to: Vector3, fov: float) -> void:
	cam.fov = fov
	cam.global_position = from
	cam.look_at(to)


func shot(name: String, n: int) -> void:
	print("FILM %s da %.2f s" % [name, f / 30.0])
	await q(n)


func _init() -> void:
	await process_frame
	await process_frame
	w = load("res://src/levels/cedar_deep/cedar_deep_world.tscn").instantiate()
	root.add_child(w)
	current_scene = w
	cam = Camera3D.new()
	cam.far = 900
	root.add_child(cam)
	s = w.get_node("LeshyScenes")
	man = s.man
	var c: Vector2 = s.center
	put_wren(Vector2(-212, 252), c)
	look(w.player.global_position + Vector3(0, 3, 4), w.player.global_position, 50)
	await q(150)
	for l in root.find_children("*", "CanvasLayer", true, false):
		l.hide()
	s.set_process(false)
	s.set_physics_process(false)
	var rng := RandomNumberGenerator.new()
	rng.seed = 23
	var best := -1
	var at := Vector2.ZERO
	var from := Vector2.ZERO
	for i in 3000:
		var a := c + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(20.0, s.radius - 20.0)
		if not s._has_room(a):
			continue
		var b := a + Vector2.from_angle(rng.randf() * TAU) * 13.0
		if not s._has_room(b):
			continue
		var ga := Vector3(a.x, w.height_at(a.x, a.y), a.y)
		var gb := Vector3(b.x, w.height_at(b.x, b.y), b.y)
		var d := (gb - ga).normalized()
		var side := d.cross(Vector3.UP)
		var ok := absf(ga.y - gb.y) < 1.5
		for e: Vector3 in [gb + Vector3.UP * 1.6, gb + d * 3.5 + side * 1.2 + Vector3.UP * 2.2, ga + d * 6.0 + side * 1.6 + Vector3.UP * 1.6]:
			for h: float in [0.4, 1.4, 2.4]:
				ok = ok and clear(e, ga + Vector3.UP * h)
		if not ok:
			continue
		var score := trunks(a, 9.0)
		if score > best:
			best = score
			at = a
			from = b
	print("FILM posto ", at, " wren ", from, " tronchi ", best)
	put_wren(from, at)
	man.stand(at, from)
	var g: Vector3 = man.global_position
	var u: Vector3 = w.player.global_position
	var dir := ((u - g) * Vector3(1, 0, 1)).normalized()
	var aside := dir.cross(Vector3.UP)
	look(u + dir * 3.5 + aside * 1.2 + Vector3.UP * 2.2, g + Vector3.UP * 1.3, 32)
	await q(120)
	print("FILM INIZIO %.2f" % (f / 30.0))
	await shot("1 da dietro Wren: e' uno dei tronchi", 60)
	man.wake(&"Watch")
	await q(105)
	look(g + dir * 5.6 + aside * 1.5 + Vector3.UP * 1.6, g + Vector3.UP * 1.25, 38)
	man.gesture(&"Mislead")
	await shot("2 svia", 150)
	man.vanish()
	await shot("3 torna albero", 165)
	look(g + dir * 3.0 - aside * 0.9 + Vector3.UP * 1.9, g + Vector3.UP * 1.65, 38)
	await shot("4 il volto esce dalla corteccia", 24)
	man.wake(&"Watch")
	await q(130)
	look(u + dir * 3.5 + aside * 1.2 + Vector3.UP * 2.2, g + Vector3.UP * 1.3, 32)
	await shot("5 da lontano torna albero", 12)
	man.vanish()
	await q(150)
	print("FILM FINE %.2f" % (f / 30.0))
	quit()
