# PROTOTYPE - NOT FOR PRODUCTION
## Percorso a celle: stesso giro, stesso lavoro, cinque modi di eseguirlo.
## godot --headless --path . -- --modo=regista --giro=1
## Modi: subito, fisso, regista_senza_worker, regista_senza_anticipo, regista.
## Con --vista (serve un display) salva fotogrammi invece di misurare.
extends Node3D

const Director := preload("res://regista/frame_director.gd")
const Job := preload("res://regista/frame_job.gd")
const World := preload("res://prova/world_builder.gd")

## Distanza (m) entro cui una cella viene chiesta.
@export var request_radius := 64.0
## Distanza (m) entro cui deve essere completa (quello che il giocatore vede).
@export var need_radius := 44.0
## Velocita' del giocatore (m/s), a passi fissi di 1/60 s.
@export var speed := 16.0
## Carico finto del resto del gioco (ms), piu' o meno `load_swing_ms`.
@export var base_load_ms := 9.0
@export var load_swing_ms := 1.5
## Fotogrammi misurati.
@export var frames := 1800
## Fotogrammi salvati con --vista.
@export var shots := PackedInt32Array([330, 345, 360, 500, 800, 1100, 1110, 1120])

const ROUTE: Array[Vector2] = [
	Vector2(0, 0), Vector2(120, 0), Vector2(170, 90), Vector2(80, 130), Vector2(200, 180),
	Vector2(320, 120), Vector2(260, 40), Vector2(380, 0), Vector2(520, 90),
]

var mode := "regista"
var scenario := "cavalcata"
var run_id := "1"
var view := false
var world: World
var director: Director
var cells: Dictionary[Vector2i, World.Cell] = {}
var queue: Array[Vector2i] = []
var player := Vector3.ZERO
var velocity := Vector3.ZERO
var frame := -30
var wake := 0
var camera: Camera3D
var busy := PackedFloat32Array()
var work := PackedFloat32Array()
var missing := PackedInt32Array()
var no_ground := 0
var draws := {}


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--modo="):
			mode = arg.trim_prefix("--modo=")
		elif arg.begins_with("--giro="):
			run_id = arg.trim_prefix("--giro=")
		elif arg == "--scenario=affanno":
			# Cavallo alato e gioco gia' carico: poco tempo per cella e poco bilancio.
			scenario = "affanno"
			speed = 32.0
			base_load_ms = 12.0
		elif arg == "--scenario=limite":
			# Volo veloce: fra richiesta e bisogno restano 0,4 s. Serve a vedere chi cede.
			scenario = "limite"
			speed = 48.0
			base_load_ms = 12.0
		elif arg.begins_with("--ultimo="):
			# Con --vista: ferma le foto a questo fotogramma (il disegno software e' lento).
			var last := int(arg.trim_prefix("--ultimo="))
			shots = PackedInt32Array(Array(shots).filter(func(v: int) -> bool: return v <= last))
		elif arg == "--vista":
			view = true
	if view:
		frames = shots[shots.size() - 1] + 5
	world = World.new()
	add_child(world)
	if mode.begins_with("regista"):
		director = Director.new()
		director.use_workers = mode != "regista_senza_worker"
		director.measure_render_tail = false
		add_child(director)
		director.set_process(false)
	_look()
	player = Vector3(ROUTE[0].x, 0, ROUTE[0].y)
	_stream()
	_finish_all()
	# L'ultimo nodo del fotogramma: fa da VSync a 60 Hz e misura il tempo occupato.
	var pacer := Node.new()
	pacer.process_priority = 2000
	pacer.set_script(_pacer_script())
	pacer.set("owner_bench", self)
	add_child(pacer)
	wake = Time.get_ticks_usec()


func _pacer_script() -> GDScript:
	var script := GDScript.new()
	script.source_code = (
		"extends Node\nvar owner_bench: Node\n"
		+ "func _process(_d: float) -> void:\n\towner_bench.end_frame()\n"
	)
	script.reload()
	return script


func _process(_delta: float) -> void:
	# Il resto del gioco (logica, invio al disegno): attesa attiva deterministica.
	var load_ms := base_load_ms + load_swing_ms * sin(frame * 0.37) * sin(frame * 0.051)
	var until := Time.get_ticks_usec() + int(load_ms * 1000.0)
	while Time.get_ticks_usec() < until:
		pass
	var before := player
	player = _on_route(maxi(frame, 0) * speed / 60.0)
	velocity = (player - before) * 60.0
	var start := Time.get_ticks_usec()
	_stream()
	if mode == "fisso":
		_fill_fixed()
	elif director != null:
		director.run_frame(director._budget_now())
	if frame >= 0:
		work.append((Time.get_ticks_usec() - start) / 1000.0)
	camera.position = player + Vector3(0, 34, 0) - _heading() * 30.0
	camera.look_at(player + _heading() * 20.0)


## Chiamata dall'ultimo nodo, a fotogramma chiuso.
func end_frame() -> void:
	var now := Time.get_ticks_usec()
	if frame >= 0 and frame < frames:
		busy.append((now - wake) / 1000.0)
		var lacking := 0
		for coords in cells:
			if _flat(world.center(coords)) <= need_radius:
				lacking += world.missing(cells[coords])
		missing.append(lacking)
		var here := Vector2i(floori(player.x / world.cell_size), floori(player.z / world.cell_size))
		if not cells.has(here) or not cells[here].collision_done:
			no_ground += 1
		if view and shots.has(frame):
			_shot(frame)
	frame += 1
	if frame == frames:
		_report()
		return
	var spare := 16667 - (Time.get_ticks_usec() - wake)
	if spare > 0:
		OS.delay_usec(spare)
	wake = Time.get_ticks_usec()


func _shot(at: int) -> void:
	var lacking := missing[missing.size() - 1]
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://misure/%s_%s_%d.png" % [scenario, mode, at])
	draws[str(at)] = {
		"mancanti": lacking,
		"draw_call": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitive": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
	}


func _flat(point: Vector3) -> float:
	return Vector2(point.x - player.x, point.z - player.z).length()


func _heading() -> Vector3:
	var move := Vector3(velocity.x, 0, velocity.z)
	return move.normalized() if move.length_squared() > 0.1 else Vector3.RIGHT


func _on_route(distance: float) -> Vector3:
	for i in ROUTE.size() - 1:
		var length := ROUTE[i].distance_to(ROUTE[i + 1])
		if distance <= length:
			var p := ROUTE[i].lerp(ROUTE[i + 1], distance / length)
			return Vector3(p.x, world.height(p.x, p.y), p.y)
		distance -= length
	return Vector3(ROUTE[-1].x, 0, ROUTE[-1].y)


## Chiede le celle entrate nel raggio e abbandona quelle uscite.
func _stream() -> void:
	var size := world.cell_size
	var here := Vector2i(floori(player.x / size), floori(player.z / size))
	var reach := ceili(request_radius / size)
	for coords: Vector2i in cells.keys():
		if _flat(world.center(coords)) > request_radius + size:
			_drop(coords)
	for dx in range(-reach, reach + 1):
		for dz in range(-reach, reach + 1):
			var coords := here + Vector2i(dx, dz)
			if not cells.has(coords) and _flat(world.center(coords)) <= request_radius:
				_request(coords)


func _request(coords: Vector2i) -> void:
	var cell := world.make_cell(coords)
	cells[coords] = cell
	var jobs := world.load_jobs(cell)
	if director != null:
		for job: Job in jobs:
			job.deadline = _due.bind(coords)
			director.submit(job)
	elif mode == "fisso":
		queue.append(coords)
	else:
		_run_now(jobs)


func _due(coords: Vector2i) -> float:
	var point := world.center(coords)
	if mode == "regista_senza_anticipo":
		return maxf(_flat(point) - need_radius, 0.0) / speed
	return Director.seconds_until(player, velocity, point, need_radius)


func _drop(coords: Vector2i) -> void:
	var cell := cells[coords]
	cells.erase(coords)
	queue.erase(coords)
	if director != null:
		for job: Job in cell.jobs:
			director.cancel(job)
		var unload := world.unload_job(cell)
		unload.deadline = func() -> float: return 3.0
		director.submit(unload)
	else:
		for job: Job in cell.jobs:
			job.release()
		_run_now([world.unload_job(cell)])


func _run_now(jobs: Array) -> void:
	for job: Job in jobs:
		for step: Callable in job.calls:
			step.call()
		job.release()


## Come GrassRing oggi: al piu' 2 celle per fotogramma, la seconda solo sotto i 3 ms, le piu'
## vicine prima.
func _fill_fixed() -> void:
	queue.sort_custom(
		func(a: Vector2i, b: Vector2i) -> bool:
			return _flat(world.center(a)) > _flat(world.center(b))
	)
	var start := Time.get_ticks_usec()
	for i in 2:
		if queue.is_empty() or Time.get_ticks_usec() - start >= 3000:
			return
		_run_now(cells[queue.pop_back()].jobs)


func _finish_all() -> void:
	if director != null:
		director.drain()
	while not queue.is_empty():
		_run_now(cells[queue.pop_back()].jobs)


func _report() -> void:
	set_process(false)
	var sorted := busy.duplicate()
	sorted.sort()
	var jobs_sorted := work.duplicate()
	jobs_sorted.sort()
	var total := 0.0
	for value in busy:
		total += value
	var out := {
		"modo": mode,
		"scenario": scenario,
		"fotogrammi": busy.size(),
		"media": total / busy.size(),
		"p95": sorted[int(busy.size() * 0.95)],
		"p99": sorted[int(busy.size() * 0.99)],
		"picco": sorted[-1],
		"oltre_16_7": Array(busy).filter(func(v: float) -> bool: return v > 16.7).size(),
		"lavori_p99": jobs_sorted[int(work.size() * 0.99)],
		"mancanti_totale": Array(missing).reduce(func(a: int, b: int) -> int: return a + b, 0),
		"mancanti_picco": Array(missing).max(),
		"fotogrammi_con_mancanti": Array(missing).filter(func(v: int) -> bool: return v > 0).size(),
		"senza_collisione_sotto": no_ground,
	}
	if view:
		out = {"modo": mode, "scenario": scenario, "viste": draws}
	else:
		out["serie"] = Array(busy)
		out["serie_mancanti"] = Array(missing)
		if director != null:
			out["costi"] = director.costs.summary()
			out["passi_troppo_grossi"] = director.oversized_kinds()
	var file := FileAccess.open(
		"res://misure/%s_%s_%s.json" % [scenario, mode, "vista" if view else run_id], FileAccess.WRITE
	)
	file.store_string(JSON.stringify(out))
	file.close()
	out.erase("serie")
	out.erase("serie_mancanti")
	out.erase("costi")
	print(JSON.stringify(out))
	if director != null:
		director.drain()
	get_tree().quit()


func _look() -> void:
	camera = Camera3D.new()
	camera.fov = 60.0
	add_child(camera)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.light_color = Color(1.0, 0.91, 0.76)
	add_child(sun)
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.85, 0.80, 0.72)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.55, 0.52, 0.75)
	environment.ambient_light_energy = 0.7
	var holder := WorldEnvironment.new()
	holder.environment = environment
	add_child(holder)
	var mark := MeshInstance3D.new()
	var mesh := CapsuleMesh.new()
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.1, 0.1, 0.45)
	mesh.material = paint
	mesh.radius = 0.9
	mesh.height = 4.0
	mark.mesh = mesh
	var follower := Node.new()
	follower.set_script(_follow_script())
	follower.set("mark", mark)
	follower.set("bench", self)
	follower.process_priority = 10
	add_child(mark)
	add_child(follower)


func _follow_script() -> GDScript:
	var script := GDScript.new()
	script.source_code = (
		"extends Node\nvar mark: Node3D\nvar bench: Node\n"
		+ "func _process(_d: float) -> void:\n"
		+ "\tmark.position = bench.player + Vector3(0, 3, 0)\n"
	)
	script.reload()
	return script
