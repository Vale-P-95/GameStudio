## Times every frame while Wren walks, on a real graphics card: slow frames with their cause and
## stretches where the card does not keep up. With `watch_picture` it looks at every picture for
## flashes too: reading pictures back costs time, so the two are never done in the same round.
extends Node

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")

## Budget of the card for a frame, and the frame nobody may see (docs/tech/misure-prestazioni.md).
const BUDGET_MS := 16.7
const SLOW_MS := 33.0
const FREEZE_MS := 100.0
## Frames after a jump of the camera that are not counted.
const SETTLE := 20
const SETTLE_USEC := 1_000_000
## The card answers with the time of a frame some frames old.
const CARD_DELAY := 3
const JUMP := 4.0
## Frames of a stretch, and how near two slow stretches are the same place (m).
const STRETCH := 60
const SAME_PLACE := 25.0
## A spot flashes when its light leaves both neighbour frames by more than this (0 to 255).
const FLASH := 11
const SMALL := Vector2i(96, 54)
## Flashing spots out of 5184 worth a line, and how many times the usual number.
const FLASH_SPOTS := 60
const FLASH_TIMES := 6.0
const KEPT_FLASHES := 12

var watch_picture := false
## Folder of the pictures of the flashes.
var folder := ""

var _wall := PackedFloat32Array()
var _gpu := PackedFloat32Array()
var _draws := 0
var _video := 0
var _slow: Array[Dictionary] = []
var _heavy: Array[Dictionary] = []
var _stretch := PackedFloat32Array()
var _last_usec := 0
var _last_at := Vector3.INF
var _settle := SETTLE
var _settled_from := 0
var _counts: Array[int] = [0, 0, 0]
var _pictures: Array[Image] = []
var _lights: Array[PackedByteArray] = []
var _flashes: Array[Dictionary] = []
var _spots := PackedFloat32Array()


func _ready() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	RenderingServer.frame_post_draw.connect(_on_frame_drawn)


## What comes now is the work of the tool, or a jump: the frames until it settles do not count.
func skip() -> void:
	_settle = SETTLE
	_settled_from = Time.get_ticks_usec()
	_pictures.clear()
	_lights.clear()


func _on_frame_drawn() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var at := camera.global_position
	var now := Time.get_ticks_usec()
	var wall := (now - _last_usec) / 1000.0
	var counts := _count()
	if _last_at.distance_to(at) > JUMP:
		skip()
	_last_at = at
	if _settle > 0 or now - _settled_from < SETTLE_USEC:
		_settle -= 1
	elif watch_picture:
		_look(at)
	else:
		_time(at, wall, counts)
	_counts = counts
	_last_usec = Time.get_ticks_usec()


func _time(at: Vector3, wall: float, counts: Array[int]) -> void:
	var rid := get_viewport().get_viewport_rid()
	var gpu := RenderingServer.viewport_get_measured_render_time_gpu(rid)
	_wall.append(wall)
	_gpu.append(gpu)
	_draws = maxi(
		_draws, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	)
	_video = maxi(_video, counts[2])
	for i in range(_slow.size() - 1, -1, -1):
		if _wall.size() - int(_slow[i]["frame"]) > CARD_DELAY:
			break
		_slow[i]["gpu"] = maxf(_slow[i]["gpu"], gpu)
	if wall > SLOW_MS:
		_slow.append(
			{"at": at, "ms": wall, "cause": _cause(counts), "gpu": gpu, "frame": _wall.size()}
		)
	_stretch.append(gpu)
	if _stretch.size() == STRETCH:
		var mean := _mean(_stretch)
		if mean > BUDGET_MS:
			_heavy.append({"at": at, "ms": mean})
		_stretch.clear()


## What the engine did during a slow frame, or "" when it is only a matter of time.
func _cause(counts: Array[int]) -> String:
	var built := counts[0] - _counts[0]
	var nodes := counts[1] - _counts[1]
	var loaded := (counts[2] - _counts[2]) / 1048576.0
	if built > 0:
		return "%d shader preparati al primo incontro" % built
	if loaded > 2.0:
		return "%.0f MB caricati nella memoria video" % loaded
	if nodes > 20:
		return "%d nodi creati in un colpo" % nodes
	return ""


func _count() -> Array[int]:
	var pipelines := 0
	for monitor in [
		Performance.PIPELINE_COMPILATIONS_CANVAS,
		Performance.PIPELINE_COMPILATIONS_MESH,
		Performance.PIPELINE_COMPILATIONS_SURFACE,
		Performance.PIPELINE_COMPILATIONS_DRAW,
	]:
		pipelines += int(Performance.get_monitor(monitor))
	return [
		pipelines,
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)),
	]


func _look(at: Vector3) -> void:
	var picture := get_viewport().get_texture().get_image()
	var small: Image = picture.duplicate()
	small.resize(SMALL.x, SMALL.y, Image.INTERPOLATE_BILINEAR)
	small.convert(Image.FORMAT_L8)
	_pictures.append(picture)
	_lights.append(small.get_data())
	if _lights.size() > 3:
		_pictures.pop_front()
		_lights.pop_front()
	if _lights.size() < 3:
		return
	var spots := count_flashes(_lights[0], _lights[1], _lights[2])
	_spots.append(spots)
	if spots < FLASH_SPOTS:
		return
	for known in _flashes:
		if (known["at"] as Vector3).distance_to(at) < SAME_PLACE:
			if known["spots"] >= spots:
				return
			_flashes.erase(known)
			break
	_flashes.append({"at": at, "spots": spots, "pictures": _pictures.duplicate()})
	_flashes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["spots"] > b["spots"])
	if _flashes.size() > KEPT_FLASHES:
		_flashes.pop_back()


## Spots of the middle picture brighter, or darker, than both the one before and the one after:
## motion changes a spot in one direction, a flash goes and comes back.
static func count_flashes(
	before: PackedByteArray, middle: PackedByteArray, after: PackedByteArray
) -> int:
	var spots := 0
	for i in middle.size():
		var a := middle[i] - before[i]
		var b := middle[i] - after[i]
		if a * b > 0 and mini(absi(a), absi(b)) > FLASH:
			spots += 1
	return spots


## Writes the slow places and the flashes in the book.
func report(book: FindingBook) -> void:
	for moment in _slow:
		if moment["cause"] == "":
			var card: bool = moment["gpu"] > moment["ms"] * 0.6
			moment["cause"] = "scheda grafica (%.0f ms)" % moment["gpu"] if card else "processore"
	for place in _by_place(_slow):
		book.add(
			"scatto",
			(
				FindingBook.Severity.SERIOUS
				if place["ms"] > FREEZE_MS
				else FindingBook.Severity.MEDIUM
			),
			place["at"],
			"fluidità",
			(
				"%d fotogrammi sopra %.0f ms, il peggiore di %.0f ms. Causa: %s."
				% [place["times"], SLOW_MS, place["ms"], place["cause"]]
			)
		)
	for place in _by_place(_heavy):
		book.add(
			"zona pesante",
			FindingBook.Severity.MEDIUM,
			place["at"],
			"scheda grafica",
			(
				"Qui la scheda grafica impiega fino a %.1f ms per fotogramma (limite %.1f)."
				% [place["ms"], BUDGET_MS]
			)
		)
	_report_flashes(book)


func _report_flashes(book: FindingBook) -> void:
	var usual := maxf(_share(_spots, 0.5), 1.0)
	for flash in _flashes:
		if flash["spots"] < usual * FLASH_TIMES:
			continue
		var name_start := "lampo_%04d_%04d" % [flash["at"].x, flash["at"].z]
		for i in 3:
			(flash["pictures"][i] as Image).save_jpg("%s/%s_%d.jpg" % [folder, name_start, i], 0.9)
		var finding := book.add(
			"lampo",
			FindingBook.Severity.MEDIUM,
			flash["at"],
			"immagine",
			(
				"Un lampo per un solo fotogramma: %d punti su %d cambiano luce e tornano indietro."
				% [flash["spots"], SMALL.x * SMALL.y]
			)
		)
		finding["photo"] = "%s_1.jpg" % name_start


## The numbers of the round, as lines of the report.
func facts() -> Array:
	if _wall.is_empty():
		return []
	var size := get_viewport().get_texture().get_image().get_size()
	return [
		["Immagine", "%d × %d" % [size.x, size.y]],
		[
			"Scheda grafica per fotogramma",
			(
				"media %.1f ms, p95 %.1f, p99 %.1f"
				% [_mean(_gpu), _share(_gpu, 0.95), _share(_gpu, 0.99)]
			)
		],
		[
			"Fotogramma intero",
			(
				"media %.1f ms, p95 %.1f, p99 %.1f"
				% [_mean(_wall), _share(_wall, 0.95), _share(_wall, 0.99)]
			)
		],
		["Fotogrammi sopra %.0f ms" % SLOW_MS, "%d su %d" % [_slow.size(), _wall.size()]],
		["Chiamate di disegno, massimo", _draws],
		["Memoria video, massimo", "%.1f GB" % (_video / 1073741824.0)],
	]


## Slow moments near each other are one place: the worst, how many, its cause.
static func _by_place(moments: Array[Dictionary]) -> Array[Dictionary]:
	var places: Array[Dictionary] = []
	var sorted := moments.duplicate()
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["ms"] > b["ms"])
	for moment: Dictionary in sorted:
		var known := false
		for place in places:
			if (place["at"] as Vector3).distance_to(moment["at"]) < SAME_PLACE:
				place["times"] += 1
				known = true
				break
		if not known:
			var place := moment.duplicate()
			place["times"] = 1
			places.append(place)
	return places


static func _mean(values: PackedFloat32Array) -> float:
	var sum := 0.0
	for value in values:
		sum += value
	return sum / maxi(values.size(), 1)


static func _share(values: PackedFloat32Array, share: float) -> float:
	if values.is_empty():
		return 0.0
	var sorted := values.duplicate()
	sorted.sort()
	return sorted[mini(int(sorted.size() * share), sorted.size() - 1)]
