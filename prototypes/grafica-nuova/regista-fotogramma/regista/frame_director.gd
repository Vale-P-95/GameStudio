# PROTOTYPE - NOT FOR PRODUCTION
## Regista del fotogramma: esegue i passi dei FrameJob entro i millisecondi che restano.
##
## Ogni fotogramma: raccoglie i lavori finiti sui worker, ordina i lavori per urgenza (tempo
## prima che servano, meno il tempo che ancora richiedono), manda la parte pura su
## WorkerThreadPool ed esegue i passi principali finche' la coda alta del loro costo sta nel
## bilancio. Un passo in ritardo puo' sforare fino a `emergency_ms`; un passo fermo da troppo
## fotogrammi parte comunque se e' il primo (nessuna attesa infinita).
##
## Thread: tutti i metodi vanno chiamati dal thread principale. Va aggiunto all'albero e
## dovrebbe girare dopo il resto del gioco (process_priority alta, gia' impostata).
## [codeblock]
## var director := preload("res://regista/frame_director.gd").new()
## add_child(director)
## director.submit(job)          # un FrameJob
## director.cancel(job)          # la cella e' uscita prima di finire
## [/codeblock]
extends Node

const Job := preload("frame_job.gd")
const CostModel := preload("cost_model.gd")

## Durata desiderata del fotogramma (ms).
@export var target_frame_ms := 16.7
## Aria lasciata libera sotto l'obiettivo (ms).
@export var margin_ms := 1.5
## Bilancio minimo garantito anche in un fotogramma gia' pieno (ms).
@export var min_budget_ms := 0.5
## Tetto del bilancio in un fotogramma vuoto (ms).
@export var max_budget_ms := 6.0
## Quanto i passi in ritardo possono spendere in un fotogramma (ms).
@export var emergency_ms := 8.0
## Fotogrammi di attesa dopo i quali un passo troppo grosso parte comunque.
@export var starve_frames := 20
## Secondi di anticipo che vale un punto di priorita'.
@export var priority_seconds := 0.5
## Lavori puri contemporanei su WorkerThreadPool.
@export var max_worker_tasks := 2
## False = anche i passi puri girano sul thread principale, dentro il bilancio.
@export var use_workers := true
## Toglie dal bilancio il tempo CPU del disegno misurato da RenderingServer.
@export var measure_render_tail := true

## Orologio in microsecondi, sostituibile nei test.
var clock: Callable = Time.get_ticks_usec
## Costi imparati, per tipo di passo.
var costs := CostModel.new()
## Ultimo bilancio concesso e speso (ms), per debug.
var last_budget_ms := 0.0
var last_spent_ms := 0.0

var _jobs: Array[Job] = []
var _running := 0
var _frame_start := 0
var _drawn := false


func _init() -> void:
	process_priority = 1000


func _ready() -> void:
	get_tree().process_frame.connect(_on_loop_start)
	get_tree().physics_frame.connect(_on_loop_start)
	RenderingServer.frame_post_draw.connect(_on_post_draw)
	if measure_render_tail:
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _exit_tree() -> void:
	get_tree().process_frame.disconnect(_on_loop_start)
	get_tree().physics_frame.disconnect(_on_loop_start)
	RenderingServer.frame_post_draw.disconnect(_on_post_draw)
	_wait_all()


func _process(_delta: float) -> void:
	run_frame(_budget_now())


## Mette in coda un lavoro.
func submit(job: Job) -> void:
	if job.calls.is_empty():
		if job.on_done.is_valid() and not job.cancelled:
			job.on_done.call()
		job.release()
		return
	job.worker_ms.resize(job.calls.size())
	_jobs.append(job)


## Abbandona un lavoro: i passi non ancora partiti non gireranno e on_done non sara' chiamata.
## Un passo gia' sul worker finisce comunque: i dati che usa devono restare validi.
func cancel(job: Job) -> void:
	job.cancelled = true


## Lavori ancora in coda (compresi quelli annullati con un worker ancora al lavoro).
func pending() -> int:
	return _jobs.size()


## Esegue subito tutto, senza bilancio (caricamento iniziale, schermate di attesa, test).
func drain() -> void:
	while not _jobs.is_empty():
		_wait_all()
		for job: Job in _jobs:
			while not job.cancelled and not job.is_done():
				_run_step(job)
		_retire()


## Un giro del regista con il bilancio dato (ms). Di norma lo chiama _process.
func run_frame(budget_ms: float) -> void:
	last_budget_ms = budget_ms
	_harvest()
	_retire()
	if _jobs.is_empty():
		last_spent_ms = 0.0
		return
	var frame_s := target_frame_ms / 1000.0
	for job: Job in _jobs:
		job.waited += 1
		var left := 0.0
		for i in range(job.next_step, job.calls.size()):
			if not (use_workers and job.pure[i]):
				left += costs.mean_ms(job.kinds[i], job.estimates[i])
		var due: float = job.deadline.call() if job.deadline.is_valid() else 1000.0
		job.slack = due - left / maxf(budget_ms, 0.1) * frame_s
		job.key = job.slack - job.priority * priority_seconds
	_jobs.sort_custom(_more_urgent)
	if use_workers:
		_dispatch()
	var start: int = clock.call()
	var spent := 0.0
	var ran := false
	for job: Job in _jobs:
		while not job.cancelled and not job.is_done() and job.task_id == -1:
			var i := job.next_step
			if use_workers and job.pure[i]:
				break
			var cost := costs.high_ms(job.kinds[i], job.estimates[i])
			var fits := spent + cost <= budget_ms
			var late := job.slack <= 0.0 and (not ran or spent + cost <= emergency_ms)
			var starved := job.waited > starve_frames and not ran
			if not (fits or late or starved):
				break
			_run_step(job)
			job.waited = 0
			ran = true
			spent = (int(clock.call()) - start) / 1000.0
	last_spent_ms = spent
	_retire()
	# Un passo puro appena liberato parte subito, senza perdere un fotogramma.
	if use_workers:
		_dispatch()


## Tipi di passo la cui coda alta supera il bilancio massimo: vanno spezzati, perche' il regista
## puo' solo rimandarli, non accorciarli. Con i worker accesi i passi puri possono comparire qui
## senza fare danni.
## [codeblock]
## for kind: StringName in director.oversized_kinds():
##     push_warning("passo da spezzare: %s" % kind)
## [/codeblock]
func oversized_kinds() -> Array[StringName]:
	var out: Array[StringName] = []
	for kind: String in costs.summary():
		if costs.high_ms(kind, 0.0) > max_budget_ms:
			out.append(StringName(kind))
	return out


## Secondi prima che `from`, muovendosi a `velocity`, arrivi entro `radius` da `target` (piano
## XZ). Chi non e' sulla rotta vale come il triplo della distanza: il giocatore puo' girare.
static func seconds_until(
	from: Vector3, velocity: Vector3, target: Vector3, radius: float, min_speed := 3.0
) -> float:
	var to := Vector2(target.x - from.x, target.z - from.z)
	var gap := to.length() - radius
	if gap <= 0.0:
		return 0.0
	var move := Vector2(velocity.x, velocity.z)
	var speed := maxf(move.length(), min_speed)
	if move.length_squared() > 0.01:
		var heading := move.normalized()
		var along := to.dot(heading)
		var side_sq := to.length_squared() - along * along
		if along > 0.0 and side_sq < radius * radius:
			return (along - sqrt(radius * radius - side_sq)) / speed
	return gap / speed * 3.0


func _budget_now() -> float:
	var used := (int(clock.call()) - _frame_start) / 1000.0
	if measure_render_tail:
		var rid := get_viewport().get_viewport_rid()
		used += RenderingServer.viewport_get_measured_render_time_cpu(rid)
		used += RenderingServer.get_frame_setup_time_cpu()
	return clampf(target_frame_ms - margin_ms - used, min_budget_ms, max_budget_ms)


func _more_urgent(a: Job, b: Job) -> bool:
	return a.key < b.key


func _on_post_draw() -> void:
	_drawn = true


## Il fotogramma comincia al primo passo di fisica o di processo dopo il disegno: cosi' l'attesa
## del limitatore (Engine.max_fps), che sta fra il disegno e il giro dopo, non conta come spesa.
## Senza disegno (headless, finestra ridotta) comincia a ogni process_frame.
func _on_loop_start() -> void:
	if _drawn or not _drawing_seen():
		_frame_start = clock.call()
	_drawn = false


## Falso quando il motore non disegna e frame_post_draw non arriva.
func _drawing_seen() -> bool:
	return DisplayServer.get_name() != "headless"


func _run_step(job: Job) -> void:
	var i := job.next_step
	var before: int = clock.call()
	job.calls[i].call()
	costs.learn(job.kinds[i], (int(clock.call()) - before) / 1000.0)
	job.next_step = i + 1
	if job.is_done() and job.on_done.is_valid() and not job.cancelled:
		job.on_done.call()


## Manda ai worker i tratti di passi puri consecutivi, dai lavori piu' urgenti.
func _dispatch() -> void:
	for job: Job in _jobs:
		if _running >= max_worker_tasks:
			return
		if job.cancelled or job.is_done() or job.task_id != -1 or not job.pure[job.next_step]:
			continue
		var end := job.next_step
		while end < job.calls.size() and job.pure[end]:
			end += 1
		job.task_end = end
		_running += 1
		job.task_id = WorkerThreadPool.add_task(
			_run_pure.bind(job, job.next_step, end), job.slack <= 0.0
		)


## Gira su un worker: tocca solo i dati del proprio lavoro.
func _run_pure(job: Job, from: int, to: int) -> void:
	for i in range(from, to):
		var before := Time.get_ticks_usec()
		job.calls[i].call()
		job.worker_ms[i] = (Time.get_ticks_usec() - before) / 1000.0


func _harvest() -> void:
	for job: Job in _jobs:
		if job.task_id != -1 and WorkerThreadPool.is_task_completed(job.task_id):
			_collect(job)


func _collect(job: Job) -> void:
	WorkerThreadPool.wait_for_task_completion(job.task_id)
	job.task_id = -1
	_running -= 1
	for i in range(job.next_step, job.task_end):
		costs.learn(job.kinds[i], job.worker_ms[i])
	job.next_step = job.task_end
	job.waited = 0
	if job.is_done() and job.on_done.is_valid() and not job.cancelled:
		job.on_done.call()


func _wait_all() -> void:
	for job: Job in _jobs:
		if job.task_id != -1:
			_collect(job)


## Toglie i lavori finiti o annullati, compattando il vettore sul posto.
func _retire() -> void:
	var kept := 0
	for job: Job in _jobs:
		if job.task_id != -1 or not (job.cancelled or job.is_done()):
			_jobs[kept] = job
			kept += 1
		else:
			job.release()
	_jobs.resize(kept)
