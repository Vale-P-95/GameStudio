## Keeps the graphics card cool while a bench measures: a card at its limit (88 °C) lowers its own
## clock, and the times it gives are no longer those of the picture. Before a measure it lets the
## card rest without drawing, if it is hot. Where the card cannot be asked it does nothing.
extends RefCounted

## Above HOT (°C) it rests, until COOL or for LONGEST (s).
const HOT := 78.0
const COOL := 66.0
const LONGEST := 90.0

## Seconds spent resting so far.
static var rested := 0.0
static var _asked := true


## What the card says now: {"gradi", "mhz"}, or nothing.
static func now() -> Dictionary:
	if not _asked:
		return {}
	var told: Array = []
	var ask := ["--query-gpu=temperature.gpu,clocks.gr", "--format=csv,noheader,nounits"]
	if OS.execute("nvidia-smi", ask, told) != 0 or told.is_empty():
		_asked = false
		return {}
	return parse(told[0])


static func parse(told: String) -> Dictionary:
	var read := told.strip_edges().get_slice("\n", 0).split_floats(",")
	return {"gradi": read[0], "mhz": read[1]} if read.size() == 2 else {}


## Waits for the card to cool down, if it is hot. The game goes on, nothing is drawn.
static func rest(tree: SceneTree) -> void:
	if float(now().get("gradi", 0.0)) <= HOT:
		return
	var began := Time.get_ticks_msec()
	var drawing := RenderingServer.render_loop_enabled
	var pace := Engine.max_fps
	RenderingServer.render_loop_enabled = false
	Engine.max_fps = 30
	while (Time.get_ticks_msec() - began) / 1000.0 < LONGEST:
		await tree.create_timer(2.0, true, false, true).timeout
		if float(now().get("gradi", 0.0)) <= COOL:
			break
	Engine.max_fps = pace
	RenderingServer.render_loop_enabled = drawing
	rested += (Time.get_ticks_msec() - began) / 1000.0
