# PROTOTYPE - NOT FOR PRODUCTION
## Impara il costo reale di ogni tipo di passo: media mobile e coda alta (quantile).
##
## Non e' thread-safe: va usato solo dal thread principale.
## [codeblock]
## var model := preload("res://regista/cost_model.gd").new()
## model.learn(&"collisione", 0.8)
## var prudente := model.high_ms(&"collisione", 1.0)
## [/codeblock]
extends RefCounted

## Campioni ricordati per tipo.
const WINDOW := 32

## Quantile usato come stima prudente del costo (0.9 = 90 esimo percentile).
var quantile := 0.9
## Peso del nuovo campione nella media mobile.
var alpha := 0.1

var _stats: Dictionary[StringName, Stat] = {}
var _scratch := PackedFloat32Array()


class Stat:
	var count := 0
	var mean := 0.0
	var high := 0.0
	var window := PackedFloat32Array()


func _init() -> void:
	_scratch.resize(WINDOW)


## Registra il costo misurato (ms) di un passo di tipo `kind`.
func learn(kind: StringName, ms: float) -> void:
	var stat: Stat = _stats.get(kind)
	if stat == null:
		stat = Stat.new()
		stat.window.resize(WINDOW)
		stat.mean = ms
		_stats[kind] = stat
	stat.window[stat.count % WINDOW] = ms
	stat.count += 1
	stat.mean = lerpf(stat.mean, ms, alpha)
	if stat.count <= 8 or stat.count % 4 == 0:
		stat.high = _quantile_of(stat)
	else:
		# Un campione peggiore alza subito la stima, senza aspettare il ricalcolo.
		stat.high = maxf(stat.high, lerpf(stat.high, ms, 0.5))


## Costo medio atteso (ms); `prior` se il tipo non e' mai stato misurato.
func mean_ms(kind: StringName, prior: float) -> float:
	var stat: Stat = _stats.get(kind)
	return prior if stat == null else stat.mean


## Costo prudente (ms, coda alta); `prior` se il tipo non e' mai stato misurato.
func high_ms(kind: StringName, prior: float) -> float:
	var stat: Stat = _stats.get(kind)
	return prior if stat == null else maxf(stat.high, stat.mean)


## Riassunto {tipo: [campioni, media, coda]} per debug e rapporti.
func summary() -> Dictionary:
	var out := {}
	for kind: StringName in _stats:
		var stat := _stats[kind]
		out[String(kind)] = [stat.count, snappedf(stat.mean, 0.001), snappedf(stat.high, 0.001)]
	return out


## Ordinamento per inserzione su un vettore gia' allocato: nessuna allocazione.
func _quantile_of(stat: Stat) -> float:
	var n := mini(stat.count, WINDOW)
	for i in n:
		var value := stat.window[i]
		var j := i - 1
		while j >= 0 and _scratch[j] > value:
			_scratch[j + 1] = _scratch[j]
			j -= 1
		_scratch[j + 1] = value
	return _scratch[clampi(ceili(quantile * n) - 1, 0, n - 1)]
