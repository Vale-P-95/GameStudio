## The colour grade of a land: one small 3D table that the tonemapper reads once per pixel, so the
## whole picture (every material, the sky, the water) moves toward the light of the concept plates
## without touching a shader. The plates have umber shadows, deeper middle tones and a fuller blue;
## the lights of a land alone gave violet shadows and pale middle tones.
##
## Values: the `grade` block of the land's `day_cycle`. A missing value leaves the picture as it is:
## - `contrast` 0..1: lifts what is over `pivot` (the OKLab lightness that stays where it is);
## - `depth` 0..1: deepens what is under it. Apart from `contrast`, or a cliff in shade goes black;
## - `shadow` / `light`: [red-green, yellow-blue] push of the dark and of the bright tones, OKLab;
## - `umber` 0..1: how far the violet of the shadows is brought to brown;
## - `saturation`: of everything; `sea_sky`: of blues and turquoises only, on top of it;
## - `leaf`: [saturation, turn] of the greens of grass and leaves only. The turn, in radians, brings
##   them toward the olive of the plates; the reds, the woods and the sky stay as they are.
## The night keeps its own blue: the grade fades out with the day.
class_name LandGrade
extends RefCounted

## Side of the table. The tonemapper reads it from edge to edge, not from centre to centre of its
## cells: each cell holds the colour of its own centre (`cell_value`), and the half cell at the two
## ends is flat. At 33 that is 4 levels of 255; at 17 it would be 8, and the darks would show it.
const SIDE := 33
## Tables from no grade to the full one: the change at dusk is under one level of 255 per step.
const STEPS := 9
## OKLab lightness under which a tone counts as shadow, and over which it counts as light.
const SHADOW_END := 0.62
const LIGHT_START := 0.58
## Hue of the violet of the shadows and of the umber they become (OKLab, radians), and the half
## width of the violets that move: navy starts at -1.55, and water in shade must stay blue.
const VIOLET := -1.0
const VIOLET_REACH := 0.55
const UMBER := Vector2(0.018, 0.034)
## Violets of more chroma than this are paint, flowers or cloth, and stay.
const PAINT_CHROMA := 0.13
## Hue of the turquoise-to-blue range (OKLab, radians) and its half width.
const SEA_SKY := -2.35
const SEA_SKY_REACH := 1.0
## Hue of grass and leaves (OKLab, radians) and its half width: ochre and turquoise stay out of it.
const LEAF := 2.2
const LEAF_REACH := 0.7

var _tables: Array[ImageTexture3D] = []
var _step := -1


func _init(spec: Dictionary) -> void:
	var full := graded_slices(spec)
	var steps: Array[Array] = []
	steps.resize(STEPS)
	var fill := func(step: int) -> void:
		steps[step] = table_slices(full, float(step) / float(STEPS - 1))
	var task := WorkerThreadPool.add_group_task(fill, STEPS, -1, true, "LandGrade steps")
	WorkerThreadPool.wait_for_group_task_completion(task)
	for step in STEPS:
		var slices: Array[Image] = []
		slices.assign(steps[step])
		var texture := ImageTexture3D.new()
		texture.create(Image.FORMAT_RGB8, SIDE, SIDE, SIDE, false, slices)
		_tables.append(texture)


## Gives the environment the table for this much daylight (0 night, 1 full day).
func apply(env: Environment, daylight: float) -> void:
	var step := roundi(clampf(daylight, 0.0, 1.0) * float(STEPS - 1))
	if step == _step and env.adjustment_color_correction == _tables[step]:
		return
	_step = step
	env.adjustment_enabled = step > 0
	env.adjustment_color_correction = _tables[step]


## The colour that a cell of the table stands for, on one axis (0..1). The two ends hold pure black
## and pure white, or the picture would lose them.
static func cell_value(cell: int) -> float:
	if cell == 0:
		return 0.0
	return 1.0 if cell == SIDE - 1 else (float(cell) + 0.5) / float(SIDE)


## Every colour of the table through the full grade, one slice of blue at a time and each slice on
## its own thread: in a row they would hold the loading of the land for half a second.
static func graded_slices(spec: Dictionary) -> Array[PackedColorArray]:
	var slices: Array[PackedColorArray] = []
	slices.resize(SIDE)
	var fill := func(b: int) -> void: slices[b] = _graded_slice(spec, b)
	var task := WorkerThreadPool.add_group_task(fill, SIDE, -1, true, "LandGrade")
	WorkerThreadPool.wait_for_group_task_completion(task)
	return slices


## The table of a grade at a strength of 0..1, from its `graded_slices`.
static func table_slices(full: Array[PackedColorArray], strength: float) -> Array[Image]:
	var slices: Array[Image] = []
	for b in SIDE:
		var bytes := PackedByteArray()
		bytes.resize(SIDE * SIDE * 3)
		var at := 0
		for g in SIDE:
			for r in SIDE:
				var from := Color(cell_value(r), cell_value(g), cell_value(b))
				var to := from.lerp(full[b][g * SIDE + r], strength)
				bytes[at] = to.r8
				bytes[at + 1] = to.g8
				bytes[at + 2] = to.b8
				at += 3
		slices.append(Image.create_from_data(SIDE, SIDE, false, Image.FORMAT_RGB8, bytes))
	return slices


static func _graded_slice(spec: Dictionary, b: int) -> PackedColorArray:
	var slice := PackedColorArray()
	slice.resize(SIDE * SIDE)
	for g in SIDE:
		for r in SIDE:
			var from := Color(cell_value(r), cell_value(g), cell_value(b))
			slice[g * SIDE + r] = graded(from, spec)
	return slice


## One colour of the screen (sRGB) through the grade.
static func graded(colour: Color, spec: Dictionary) -> Color:
	var lab := to_oklab(colour)
	var tone := Vector2(lab.y, lab.z)
	var chroma := tone.length()
	var hue := tone.angle()
	var dark := 1.0 - smoothstep(0.0, SHADOW_END, lab.x)
	# Pure black has no colour to show: the push grows from it.
	dark *= smoothstep(0.0, 0.18, lab.x)
	var bright := smoothstep(LIGHT_START, 1.0, lab.x) * (1.0 - smoothstep(0.93, 1.0, lab.x))

	var violet := _near(hue, VIOLET, VIOLET_REACH) * (1.0 - smoothstep(0.55, 0.78, lab.x))
	violet *= 1.0 - smoothstep(PAINT_CHROMA * 0.6, PAINT_CHROMA * 1.4, chroma)
	violet *= smoothstep(0.0, 0.18, lab.x)
	var umber: float = violet * float(spec.get("umber", 0.0))
	tone = tone.lerp(UMBER, umber)

	var blue := _near(hue, SEA_SKY, SEA_SKY_REACH) * smoothstep(0.02, 0.05, chroma)
	tone *= float(spec.get("saturation", 1.0)) * lerpf(1.0, float(spec.get("sea_sky", 1.0)), blue)
	var leaf := _pair(spec.get("leaf", [1.0, 0.0]))
	var green := _near(hue, LEAF, LEAF_REACH) * smoothstep(0.02, 0.05, chroma)
	tone = (tone * lerpf(1.0, leaf.x, green)).rotated(-leaf.y * green)
	tone += _pair(spec.get("shadow", [])) * dark + _pair(spec.get("light", [])) * bright

	lab.x = curve(
		lab.x,
		float(spec.get("contrast", 0.0)),
		float(spec.get("depth", 0.0)),
		float(spec.get("pivot", 0.6))
	)
	return from_oklab(Vector3(lab.x, tone.x, tone.y))


## S curve through 0, `pivot` and 1: darker under the pivot, brighter over it.
static func curve(value: float, contrast: float, depth: float, pivot: float) -> float:
	if value <= 0.0 or value >= 1.0:
		return clampf(value, 0.0, 1.0)
	if value < pivot:
		return pivot * pow(value / pivot, 1.0 + depth)
	return 1.0 - (1.0 - pivot) * pow((1.0 - value) / (1.0 - pivot), 1.0 + contrast)


## Bjorn Ottosson's OKLab: equal steps look equal, and hues hold while the lightness moves.
static func to_oklab(colour: Color) -> Vector3:
	var c := colour.srgb_to_linear()
	var l := pow(maxf(0.4122214708 * c.r + 0.5363325363 * c.g + 0.0514459929 * c.b, 0.0), 1.0 / 3.0)
	var m := pow(maxf(0.2119034982 * c.r + 0.6806995451 * c.g + 0.1073969566 * c.b, 0.0), 1.0 / 3.0)
	var s := pow(maxf(0.0883024619 * c.r + 0.2817188376 * c.g + 0.6299787005 * c.b, 0.0), 1.0 / 3.0)
	return Vector3(
		0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
		1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
		0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
	)


static func from_oklab(lab: Vector3) -> Color:
	var l := pow(lab.x + 0.3963377774 * lab.y + 0.2158037573 * lab.z, 3.0)
	var m := pow(lab.x - 0.1055613458 * lab.y - 0.0638541728 * lab.z, 3.0)
	var s := pow(lab.x - 0.0894841775 * lab.y - 1.2914855480 * lab.z, 3.0)
	var linear := Color(
		maxf(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, 0.0),
		maxf(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, 0.0),
		maxf(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s, 0.0)
	)
	return linear.linear_to_srgb().clamp()


## 1 at `centre`, 0 from `reach` radians away.
static func _near(hue: float, centre: float, reach: float) -> float:
	return 1.0 - smoothstep(reach * 0.35, reach, absf(angle_difference(hue, centre)))


static func _pair(values: Array) -> Vector2:
	return Vector2(values[0], values[1]) if values.size() == 2 else Vector2.ZERO
