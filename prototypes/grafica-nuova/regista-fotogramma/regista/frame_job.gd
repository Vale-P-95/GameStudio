# PROTOTYPE - NOT FOR PRODUCTION
## Un lavoro pesante dichiarato come sequenza di passi piccoli.
##
## I passi di uno stesso lavoro girano in ordine, mai due insieme: possono quindi passarsi dati
## attraverso un Dictionary o un oggetto condiviso senza lock.
## [codeblock]
## var job := FrameJob.new(&"cella 3,4", 1)
## job.deadline = func() -> float: return secondi_prima_che_serva()
## job.add_pure(&"erba_dati", _calcola_buffer.bind(dati), 2.0)  # su WorkerThreadPool
## job.add_main(&"erba_nodo", _crea_multimesh.bind(dati), 0.5)  # sul thread principale
## director.submit(job)
## [/codeblock]
extends RefCounted

## Nome leggibile (debug).
var name: StringName
## Piu' alto = piu' importante a parita' di urgenza.
var priority := 0
## Callable() -> float: secondi prima che il risultato serva (<= 0 = gia' in ritardo).
## Vuoto = nessuna fretta. Chiamata sul thread principale, una volta per fotogramma.
var deadline := Callable()
## Chiamata sul thread principale quando l'ultimo passo e' finito.
var on_done := Callable()

var kinds: Array[StringName] = []
var calls: Array[Callable] = []
var pure: Array[bool] = []
var estimates := PackedFloat32Array()

## Stato gestito dal regista.
var next_step := 0
var task_id := -1
var task_end := 0
var cancelled := false
var slack := 0.0
var key := 0.0
var waited := 0
var worker_ms := PackedFloat32Array()


func _init(job_name: StringName = &"", job_priority := 0) -> void:
	name = job_name
	priority = job_priority


## Passo sul thread principale (nodi, risorse, collisioni). `estimate_ms` vale finche' il
## regista non ha misurato quel tipo.
func add_main(kind: StringName, call: Callable, estimate_ms := 1.0) -> void:
	_add(kind, call, false, estimate_ms)


## Passo puro (solo calcolo su dati propri: niente SceneTree, niente nodi): puo' andare su
## WorkerThreadPool.
func add_pure(kind: StringName, call: Callable, estimate_ms := 1.0) -> void:
	_add(kind, call, true, estimate_ms)


## True quando tutti i passi sono stati eseguiti.
func is_done() -> bool:
	return next_step >= calls.size()


## Lascia andare le Callable: spesso sono legate a chi tiene il lavoro (cella -> lavoro ->
## Callable -> cella), un ciclo di RefCounted che non si libererebbe mai. Il regista la chiama
## quando il lavoro esce dalla coda; chi esegue i passi da se' deve chiamarla a mano.
func release() -> void:
	next_step = 0
	kinds.clear()
	calls.clear()
	pure.clear()
	estimates.clear()
	deadline = Callable()
	on_done = Callable()


func _add(kind: StringName, call: Callable, is_pure: bool, estimate_ms: float) -> void:
	kinds.append(kind)
	calls.append(call)
	pure.append(is_pure)
	estimates.append(estimate_ms)
