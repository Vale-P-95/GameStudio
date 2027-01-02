## The sand of the harbour: one material for the dry beach and for the bed under the sea, and the
## prints Wren leaves on it until a wave takes them back.
class_name HarbourSand
extends Node

const SURFACE := preload("res://src/levels/narrows_porto/sabbia.gdshader")
const MAPS := "res://assets/art/environments/narrows_sabbia/"
## Which state of the sand each pair of samplers of the shader takes.
const STATES := {
	"dry": "asciutta",
	"firm": "compatta",
	"ripple": "increspata",
	"shell": "conchiglie",
	"trod": "smossa",
}
## Samplers of the gravel and of the damp sand by the pools, and what the built shore calls them.
const GRAVEL := {
	"gravel_albedo": "ghiaia_colore",
	"gravel_normal": "ghiaia_normali",
	"gravel_spots": "macchie",
	"pool_albedo": "sabbia_colore",
	"pool_normal": "sabbia_normali",
}
## What fills a channel of the maps of the prints, as sand_prints.gdshaderinc reads them: metres,
## and rise over run.
const DEEPEST := 0.10
const STEEPEST := 2.0
## The two maps: metres across and texels. The fine one is near the eye, the wide one carries the
## trail away. 5.3 + 3.0 MB.
const NEAR := Vector2(10.24, 1024)
const WIDE := Vector2(30.72, 768)
## Width and length of her boot (m), and how deep it goes walking in dry and in wet sand.
const BOOT := Vector2(0.108, 0.285)
const DEPTH := Vector2(0.050, 0.013)
## Height over the sea where the sand begins to dry, and where it is dry (m).
const DAMP := Vector2(0.13, 0.24)
## Metres under the height the tide left hours ago where the sand is as damp as it gets: as in the
## shader.
const EBB_FADES := 0.45
## Seconds the wind takes to smooth a print in dry sand. In wet sand it waits for the water.
const DRY_LIFE := 900.0
const WET_LIFE := 2400.0
## Prints kept in the whole beach, and how many are looked at in a tick for water over them.
const KEPT := 1200
const LOOKED_AT := 40
## How far she sinks in dry sand (m), and how fast she goes down and comes up (1/s).
const SINKS := 0.035
const SINK_RATE := 9.0
## Seconds wet sand stays squeezed dry round a foot that stands on it, and after it left.
const PALES := 0.12
const DARKENS := 1.1
## Speeds (m/s) between which a step goes from the lightest to the heaviest.
const PACES := Vector2(1.2, 6.5)
## A fall this fast (m/s) doubles the depth of a print.
const HARD_FALL := 7.0
## Higher than this she may stand on stone or wood: only the ground can tell (m).
const SAND_TOP := 0.35
## What the steps are called on sand (data/porto_suoni.json).
const SOUND := "sand"


## One print, in the two maps, and where its bottom is.
class Mark:
	var near: FootprintField.Print
	var wide: FootprintField.Print
	var at := Vector3.ZERO
	var way := Vector2.UP
	var damp := 0.0


var material := ShaderMaterial.new()
var sea: HarbourSea:
	set(value):
		sea = value
		sea.level_changed.connect(_on_level_changed)
		_on_level_changed(sea.level)
var walker: Player:
	set(who):
		walker = who
		_watch()
## Says what the ground at a point (Vector3) is made of, as the steps hear it.
var floor_at: Callable

var near := FootprintField.new()
var wide := FootprintField.new()
var spray := SandSpray.new()
var feet: TreadingFeet

var _marks: Array[Mark] = []
var _next := 0
## The print under each foot, while it stands.
var _under: Array[Mark] = [null, null]
## x, z, how pale the wet sand is round each foot.
var _pale: PackedVector4Array = [Vector4.ZERO, Vector4.ZERO]
var _planter: FootPlanter


func _init() -> void:
	material.shader = SURFACE
	for part: String in STATES:
		var named := MAPS + "sabbia_" + String(STATES[part])
		material.set_shader_parameter(StringName(part + "_albedo"), load(named + "_colore.webp"))
		material.set_shader_parameter(StringName(part + "_normal"), load(named + "_normali.webp"))
	_set_field(near, "near", NEAR)
	_set_field(wide, "wide", WIDE)
	# The wide map has larger squares: more prints fall in each.
	wide.most_in_a_tile = 160
	add_child(spray)


## Takes from the material of a built shore the gravel on its sand, and the sand by its pools.
func take_gravel(from: ShaderMaterial) -> void:
	for part: String in GRAVEL:
		material.set_shader_parameter(
			StringName(part), from.get_shader_parameter(StringName(GRAVEL[part]))
		)


func _set_field(field: FootprintField, named: String, size: Vector2) -> void:
	field.named = named
	field.span = size.x
	field.side = int(size.y)
	field.deepest = DEEPEST
	field.steepest = STEEPEST
	field.press_seconds = 0.06
	field.dress(material)
	add_child(field)


## The sun whose light the walls of a print stop.
func lit_by(sun: DirectionalLight3D) -> void:
	near.lit_by(sun)


func _on_level_changed(_height: float) -> void:
	material.set_shader_parameter(&"stood", sea.stood)


func _watch() -> void:
	if feet != null:
		feet.queue_free()
		feet = null
	_planter = null
	_under = [null, null]
	if walker == null:
		return
	feet = TreadingFeet.new()
	add_child(feet)
	feet.watch(walker)
	_planter = feet.planter()
	feet.stood.connect(_on_stood)
	feet.left.connect(_on_left)


func _physics_process(delta: float) -> void:
	if sea == null:
		return
	_wash()
	_squeeze(delta)
	_sink(delta)


func _on_stood(i: int, at: Vector3, way: Vector2, fell: float) -> void:
	_under[i] = null
	if not is_sand(at) or depth_of_water(at) > 0.03:
		return
	var weight := lerpf(0.85, 1.25, effort()) + clampf(fell / HARD_FALL, 0.0, 1.2)
	_under[i] = tread(at, way, i == 1, weight)
	if fell > 2.0:
		spray.thud(at, clampf(fell / HARD_FALL, 0.0, 1.0), _under[i].damp)


func _on_left(i: int, at: Vector3, going: Vector3) -> void:
	var mark := _under[i]
	_under[i] = null
	if mark == null:
		return
	var push := effort()
	near.lift(mark.near, push)
	wide.lift(mark.wide, push)
	var toes := Vector3(at.x, mark.at.y, at.z)
	spray.kick(toes, going, mark.way, 0.25 + 0.75 * push, mark.damp)


## How hard she pushes the ground, 0 walking slowly to 1 running.
func effort() -> float:
	var pace := Vector2(walker.velocity.x, walker.velocity.z).length()
	return clampf(inverse_lerp(PACES.x, PACES.y, pace), 0.0, 1.0)


func depth_of_water(at: Vector3) -> float:
	var top := sea.surface_at(at)
	return 0.0 if is_nan(top) else top - at.y


## 0 where the sand is dry, 1 where the waves keep it wet or the tide has just left it.
func damp_at(at: Vector3) -> float:
	var by_waves := 1.0 - smoothstep(DAMP.x, DAMP.y, at.y - sea.level)
	if sea.stood.y <= sea.level + 0.02:
		return by_waves
	return maxf(by_waves, 1.0 - smoothstep(sea.stood.y - EBB_FADES, sea.stood.y, at.y))


## True where a boot at `at` leaves its print: low by the sea, or on sand among higher rocks.
func is_sand(at: Vector3) -> bool:
	if at.y < SAND_TOP:
		return true
	return floor_at.is_valid() and floor_at.call(at) == SOUND


## Leaves the print of a boot at `at`, toes along `way` (x, z). `weight` multiplies its depth.
func tread(at: Vector3, way: Vector2, right: bool, weight := 1.0) -> Mark:
	var mark := Mark.new()
	mark.at = at
	mark.way = way
	mark.damp = damp_at(at)
	var deep := lerpf(DEPTH.x, DEPTH.y, mark.damp) * weight
	var kind := FootprintField.Kind.BOOT
	var sand := FootprintField.Surface.SAND + mark.damp
	var life := lerpf(DRY_LIFE, WET_LIFE, mark.damp)
	var toes := Vector3(way.x, 0.0, way.y)
	mark.near = near.stamp(at, toes, kind, BOOT, deep, sand, not right, life)
	mark.wide = wide.stamp(at, toes, kind, BOOT, deep, sand, not right, life)
	_marks.append(mark)
	if _marks.size() > KEPT:
		_marks = _marks.slice(KEPT / 16)
	return mark


## How many prints are still to be seen.
func prints_left() -> int:
	return _marks.size()


## A few prints in turn: those with water over them are smoothed out.
func _wash() -> void:
	for n in mini(LOOKED_AT, _marks.size()):
		_next = _next - 1 if _next > 0 else _marks.size() - 1
		if _next < 0 or _next >= _marks.size():
			return
		var mark := _marks[_next]
		if depth_of_water(mark.at) > 0.004:
			near.wash(mark.near)
			wide.wash(mark.wide)
			_marks.remove_at(_next)


func _squeeze(delta: float) -> void:
	for i in _under.size():
		var mark := _under[i]
		var now := _pale[i]
		if mark != null and mark.damp > 0.0:
			if Vector2(now.x, now.y).distance_to(Vector2(mark.at.x, mark.at.z)) > 0.01:
				now = Vector4(mark.at.x, mark.at.z, 0.0, 0.0)
			now.z = minf(now.z + delta / PALES, 1.0)
		elif now.z > 0.0:
			now.z = maxf(now.z - delta / DARKENS, 0.0)
		else:
			continue
		_pale[i] = now
		material.set_shader_parameter(&"squeezed", _pale)


## Her boots go down into dry sand.
func _sink(delta: float) -> void:
	if _planter == null:
		return
	var deep := 0.0
	var at := walker.global_position
	if walker.is_on_floor() and is_sand(at):
		deep = SINKS * (1.0 - damp_at(at))
	_planter.sink = lerpf(_planter.sink, deep, 1.0 - exp(-SINK_RATE * delta))
