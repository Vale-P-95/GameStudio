# PROTOTYPE - NOT FOR PRODUCTION
## Test headless del regista: godot --headless --path . --script res://tests/test_runner.gd
## Esce con codice diverso da 0 se qualcosa fallisce o un test non arriva in fondo.
extends SceneTree

const Director := preload("res://regista/frame_director.gd")
const Job := preload("res://regista/frame_job.gd")
const CostModel := preload("res://regista/cost_model.gd")
const World := preload("res://prova/world_builder.gd")

var passed := 0
var failed := 0
var now := 0
var log_: Array[String] = []


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for test: String in [
		"test_cost_model", "test_budget", "test_order", "test_late_and_starved",
		"test_pure_on_worker", "test_cancel", "test_drain", "test_seconds_until",
		"test_load_unload_leak", "test_default_process",
	]:
		now = 0
		log_.clear()
		if await call(test) != true:
			failed += 1
			printerr("FAIL %s: non e' arrivato in fondo" % test)
	print("Risultato: %d controlli passati, %d falliti" % [passed, failed])
	quit(1 if failed > 0 else 0)


func check(ok: bool, label: String) -> void:
	if ok:
		passed += 1
	else:
		failed += 1
		printerr("FAIL " + label)


## Regista con orologio finto: il tempo passa solo quando un passo lo consuma.
func _director(workers := false) -> Director:
	var d := Director.new()
	d.use_workers = workers
	d.measure_render_tail = false
	d.clock = func() -> int: return now
	root.add_child(d)
	d.set_process(false)
	return d


func _work(label: String, ms: float) -> void:
	now += int(ms * 1000.0)
	log_.append(label)


func _job(label: String, steps: int, ms: float, due := 100.0, priority := 0) -> Job:
	var job := Job.new(label, priority)
	job.deadline = func() -> float: return due
	for i in steps:
		job.add_main(&"passo_" + label, _work.bind(label + str(i), ms), ms)
	return job


func test_cost_model() -> bool:
	var m := CostModel.new()
	check(is_equal_approx(m.high_ms(&"x", 3.0), 3.0), "stima iniziale usata senza campioni")
	for i in 100:
		m.learn(&"x", 10.0 if i % 5 == 0 else 1.0)
	check(m.mean_ms(&"x", 0.0) > 1.0 and m.mean_ms(&"x", 0.0) < 5.0, "media fra i due costi")
	check(m.high_ms(&"x", 0.0) >= 9.0, "la coda alta vede il 20% lento")
	for i in 200:
		m.learn(&"x", 1.0)
	check(m.high_ms(&"x", 0.0) < 1.5, "la coda dimentica i vecchi picchi")
	return true


func test_budget() -> bool:
	var d := _director()
	d.submit(_job("a", 10, 2.0))
	d.run_frame(5.0)
	check(log_.size() == 2, "con 5 ms entrano 2 passi da 2 ms, non %d" % log_.size())
	check(d.last_spent_ms <= 5.0, "speso oltre il bilancio")
	d.run_frame(5.0)
	check(log_.size() == 4 and log_[3] == "a3", "i passi proseguono in ordine")
	d.free()
	return true


func test_order() -> bool:
	var d := _director()
	d.submit(_job("lontano", 1, 1.0, 10.0))
	d.submit(_job("vicino", 1, 1.0, 1.0))
	d.submit(_job("importante", 1, 1.0, 1.2, 2))
	d.run_frame(10.0)
	check(log_ == ["importante0", "vicino0", "lontano0"], "ordine per urgenza: %s" % [log_])
	check(d.pending() == 0, "coda vuota a lavori finiti")
	d.free()
	return true


func test_late_and_starved() -> bool:
	var d := _director()
	d.submit(_job("tardi", 4, 3.0, 0.0))
	d.run_frame(0.5)
	check(log_.size() == 2, "in ritardo: fino a emergency_ms (8), passi fatti %d" % log_.size())
	d.drain()
	log_.clear()
	d.submit(_job("enorme", 1, 30.0))
	for i in d.starve_frames:
		d.run_frame(2.0)
	check(log_.is_empty(), "un passo troppo grosso aspetta")
	d.run_frame(2.0)
	check(log_.size() == 1, "ma non per sempre")
	check(d.oversized_kinds() == [&"passo_enorme"], "e viene segnalato: %s" % [d.oversized_kinds()])
	d.free()
	return true


func test_pure_on_worker() -> bool:
	var d := _director(true)
	var data := {}
	var job := Job.new(&"puro")
	job.add_pure(&"calcolo", func() -> void: data["thread"] = OS.get_thread_caller_id())
	job.add_pure(&"calcolo", func() -> void: data["n"] = 41)
	job.add_main(&"usa", func() -> void: data["n"] += 1)
	var finished := [false]
	job.on_done = func() -> void: finished[0] = true
	d.submit(job)
	var frames := 0
	while d.pending() > 0 and frames < 500:
		d.run_frame(5.0)
		OS.delay_msec(1)
		frames += 1
	check(data.get("n") == 42, "il passo principale vede i dati del worker")
	check(data.get("thread") != OS.get_main_thread_id(), "il passo puro gira fuori dal principale")
	check(finished[0], "on_done chiamata")
	d.free()
	return true


func test_cancel() -> bool:
	var d := _director(true)
	var ran := [0]
	var job := Job.new(&"annullato")
	job.add_pure(&"lento", func() -> void: OS.delay_msec(20))
	job.add_main(&"mai", func() -> void: ran[0] += 1)
	job.on_done = func() -> void: ran[0] += 1
	d.submit(job)
	d.run_frame(5.0)
	d.cancel(job)
	var frames := 0
	while d.pending() > 0 and frames < 500:
		d.run_frame(5.0)
		OS.delay_msec(1)
		frames += 1
	check(d.pending() == 0, "il lavoro annullato esce dalla coda")
	check(ran[0] == 0, "nessun passo ne' on_done dopo l'annullo")
	d.free()
	return true


func test_drain() -> bool:
	var d := _director(true)
	d.submit(_job("a", 3, 1.0))
	var job := Job.new(&"misto")
	job.add_pure(&"p", _work.bind("puro", 1.0))
	job.add_main(&"m", _work.bind("main", 1.0))
	d.submit(job)
	d.drain()
	check(d.pending() == 0 and log_.size() == 5, "drain esegue tutto: %s" % [log_])
	d.free()
	return true


func test_seconds_until() -> bool:
	var v := Vector3(10, 0, 0)
	var ahead := Director.seconds_until(Vector3.ZERO, v, Vector3(100, 0, 0), 20.0)
	var behind := Director.seconds_until(Vector3.ZERO, v, Vector3(-100, 0, 0), 20.0)
	check(is_equal_approx(ahead, 8.0), "davanti: 80 m a 10 m/s, non %f" % ahead)
	check(behind > ahead * 2.0, "alle spalle e' molto meno urgente")
	check(Director.seconds_until(Vector3.ZERO, v, Vector3(5, 0, 0), 20.0) == 0.0, "dentro = 0")
	return true


## Carica e scarica le stesse celle piu' volte: oggetti e nodi tornano alla linea di base.
func test_load_unload_leak() -> bool:
	var d := _director(true)
	d.clock = Time.get_ticks_usec
	var world := World.new()
	root.add_child(world)
	var base := 0.0
	var base_nodes := 0.0
	# Il primo ciclo riempie le cache (scene campione, materiali comuni): la base viene dopo.
	for cycle in 6:
		var cells: Array[World.Cell] = []
		for x in 3:
			var cell := world.make_cell(Vector2i(x, 0))
			cells.append(cell)
			for job: Job in world.load_jobs(cell):
				d.submit(job)
		d.drain()
		check(world.missing(cells[0]) == 0, "cella completa dopo il carico")
		for cell in cells:
			d.submit(world.unload_job(cell))
		d.drain()
		cells.clear()
		await process_frame
		var objects := Performance.get_monitor(Performance.OBJECT_COUNT)
		var nodes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
		if cycle == 1:
			base = objects
			base_nodes = nodes
		elif cycle == 5:
			print("  oggetti dopo ciclo 2: %d, dopo ciclo 6: %d" % [base, objects])
			check(nodes == base_nodes, "nodi %d -> %d" % [base_nodes, nodes])
			check(objects <= base, "oggetti %d -> %d" % [base, objects])
	world.free()
	d.free()
	return true


## Configurazione di fabbrica (orologio vero, coda del disegno misurata): gira da _process.
func test_default_process() -> bool:
	var d := Director.new()
	root.add_child(d)
	var ran := [false]
	var job := Job.new(&"vero")
	job.add_main(&"passo", func() -> void: ran[0] = true)
	d.submit(job)
	await process_frame
	await process_frame
	check(ran[0] and d.pending() == 0, "il regista lavora da solo")
	check(d.last_budget_ms >= d.min_budget_ms and d.last_budget_ms <= d.max_budget_ms, "bilancio nei limiti")
	d.free()
	return true
