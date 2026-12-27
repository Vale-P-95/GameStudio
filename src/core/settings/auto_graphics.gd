## Picks the 3D resolution and the quality for the computer the game runs on: a first guess from
## the kind of card and the size of the screen, then steps up or down following the time the
## card takes to draw. The first step is the full picture, untouched.
##
## Pure logic: feed it `add_sample` and read `step`. AutoGraphicsDriver does the measuring.
class_name AutoGraphics
extends RefCounted

## Frame time aimed at when no lower limit is asked for.
const TARGET_FPS := 60.0
## Seconds of samples judged together.
const WINDOW := 1.5
## Share of the frame the card may take before the picture is made lighter, and the share it
## must stay under, predicted at the richer step, before it is made richer again.
const TOO_SLOW := 0.95
const ROOM := 0.87
## Windows in a row needed to step down or up.
const SLOW_WINDOWS := 2
const ROOMY_WINDOWS := 4
## Seconds after a change in which samples are thrown away (the buffers are being rebuilt).
const SETTLE := 2.0
## A step up undone within this many seconds is not tried again.
const REGRET := 60.0
## Scales tried before the quality itself is lowered, down to the floor of the screen.
const SCALES: Array[float] = [1.0, 0.9, 0.83, 0.77, 0.72, 0.67, 0.59, 0.5]
const FLOOR := 0.67
## From 4K up the floor is lower: half of 4K is still 1080 lines.
const FLOOR_4K := 0.5
const PIXELS_4K := 3840 * 2160
## Most pixels of the first guess on a separate card: a little over 1080p.
const FIRST_GUESS_PIXELS := 2_250_000

## The steps for this screen, richest first: {scale: float, quality: GraphicsSettings.Quality}.
var ladder: Array[Dictionary] = []
## Index in `ladder`.
var step := 0
## Milliseconds the card has for one frame.
var frame_ms := 1000.0 / TARGET_FPS
## The screen and the frame limit the ladder was made for.
var output: Vector2i
var fps_limit: int

var _samples := PackedFloat32Array()
var _window_time := 0.0
var _slow := 0
var _roomy := 0
var _settling := SETTLE
var _clock := 0.0
var _climbed_at := -INF
## Richest step still allowed, raised when a climb had to be undone.
var _ceiling := 0


func _init(screen: Vector2i = Vector2i(1920, 1080), limit: int = 0) -> void:
	output = screen
	fps_limit = limit
	ladder = make_ladder(output)
	var target := TARGET_FPS if fps_limit <= 0 else minf(float(fps_limit), TARGET_FPS)
	frame_ms = 1000.0 / target


static func make_ladder(output: Vector2i) -> Array[Dictionary]:
	var floor_scale := FLOOR_4K if output.x * output.y >= PIXELS_4K else FLOOR
	var steps: Array[Dictionary] = []
	for scale in SCALES:
		if scale >= floor_scale:
			steps.append({"scale": scale, "quality": GraphicsSettings.Quality.HIGH})
	var lowest: float = steps[-1]["scale"]
	steps.append({"scale": lowest, "quality": GraphicsSettings.Quality.MEDIUM})
	steps.append({"scale": lowest, "quality": GraphicsSettings.Quality.LOW})
	for scale in SCALES:
		if scale < lowest:
			steps.append({"scale": scale, "quality": GraphicsSettings.Quality.LOW})
	return steps


## Where to start on a computer never measured. `device` is a RenderingDevice.DeviceType.
func first_guess(device: int, output: Vector2i) -> int:
	for i in ladder.size():
		var quality: int = ladder[i]["quality"]
		var scale: float = ladder[i]["scale"]
		match device:
			RenderingDevice.DEVICE_TYPE_DISCRETE_GPU:
				if output.x * output.y * scale * scale <= FIRST_GUESS_PIXELS:
					return i
			RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU:
				if quality == GraphicsSettings.Quality.MEDIUM:
					return i
			_:
				if quality == GraphicsSettings.Quality.LOW:
					return i
	return ladder.size() - 1


## Takes up from a step, saved or guessed.
func start_at(index: int) -> void:
	step = clampi(index, 0, ladder.size() - 1)
	rest()
	_ceiling = 0
	_climbed_at = -INF


## Forgets the samples gathered: after a pause, a loading screen or a change of land.
func rest(seconds: float = SETTLE) -> void:
	_samples.clear()
	_window_time = 0.0
	_slow = 0
	_roomy = 0
	_settling = seconds


## One frame: `gpu_ms` taken by the card, `delta` seconds since the last. True when `step` moved.
func add_sample(gpu_ms: float, delta: float) -> bool:
	_clock += delta
	if _settling > 0.0:
		_settling -= delta
		return false
	if gpu_ms <= 0.0:
		return false
	_samples.append(gpu_ms)
	_window_time += delta
	if _window_time < WINDOW:
		return false
	_samples.sort()
	# The 80th percentile: single spikes do not count, a heavy stretch does.
	var time := _samples[int((_samples.size() - 1) * 0.8)]
	_samples.clear()
	_window_time = 0.0
	return _judge(time)


func _judge(time: float) -> bool:
	if time > frame_ms * TOO_SLOW:
		_roomy = 0
		_slow += 1
		if _slow < SLOW_WINDOWS or step >= ladder.size() - 1:
			return false
		if _clock - _climbed_at < REGRET:
			_ceiling = step + 1
		# Far over the budget: two steps at once.
		var jump := 2 if time > frame_ms * 1.35 else 1
		_move(mini(step + jump, ladder.size() - 1))
		return true
	_slow = 0
	if step <= _ceiling or time * _cost_ratio(step - 1) > frame_ms * ROOM:
		_roomy = 0
		return false
	_roomy += 1
	if _roomy < ROOMY_WINDOWS:
		return false
	_climbed_at = _clock
	_move(step - 1)
	return true


## How much dearer the step `richer` is than the present one, erring on the safe side.
func _cost_ratio(richer: int) -> float:
	if ladder[richer]["quality"] != ladder[step]["quality"]:
		return 1.2
	var ratio: float = ladder[richer]["scale"] / ladder[step]["scale"]
	return ratio * ratio


func _move(index: int) -> void:
	step = index
	rest()
