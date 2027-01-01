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
## Prints kept: the array of the shader.
const KEPT := 48
## Metres between a print and the next (one step of Wren walking), half the width of the gait,
## and how far the toes turn out (rad).
const STRIDE := 0.66
const APART := 0.1
const TOES_OUT := 0.1
## Added to what is left of a print of the left foot: the shader mirrors the boot.
const LEFT_FOOT := 2.0
## Higher than this she may stand on stone or wood: only the ground can tell (m).
const SAND_TOP := 0.35
## What the steps are called on sand (data/porto_suoni.json).
const SOUND := "sand"
## What the water takes of a print in a second.
const WASHED := 3.0
## Metres round a print beyond which the shader does not see it.
const PRINT_REACH := 0.28

var material := ShaderMaterial.new()
var sea: HarbourSea
var walker: Player
## Says what the ground at a point (Vector3) is made of, as the steps hear it.
var floor_at: Callable

var _prints: PackedVector4Array = []
var _heights: PackedFloat32Array = []
var _last := Vector3.INF
var _foot := 1.0


func _init() -> void:
	material.shader = SURFACE
	for part: String in STATES:
		var named := MAPS + "sabbia_" + String(STATES[part])
		material.set_shader_parameter(StringName(part + "_albedo"), load(named + "_colore.webp"))
		material.set_shader_parameter(StringName(part + "_normal"), load(named + "_normali.webp"))
	material.set_shader_parameter(&"sole_dry", load(MAPS + "orma_asciutta.png"))
	material.set_shader_parameter(&"sole_wet", load(MAPS + "orma_bagnata.png"))


## Takes from the material of a built shore the gravel on its sand, and the sand by its pools.
func take_gravel(from: ShaderMaterial) -> void:
	for part: String in GRAVEL:
		material.set_shader_parameter(
			StringName(part), from.get_shader_parameter(StringName(GRAVEL[part]))
		)


func _physics_process(delta: float) -> void:
	if walker == null or sea == null:
		return
	var at := walker.global_position
	if walker.is_on_floor():
		var gone := Vector2(at.x - _last.x, at.z - _last.z)
		if _last == Vector3.INF or gone.length() > STRIDE * 3.0:
			_last = at
		elif gone.length() >= STRIDE:
			var way := gone.normalized()
			_foot = -_foot
			var aside := Vector2(-way.y, way.x) * APART * _foot
			var foot := Vector3(at.x + aside.x, at.y, at.z + aside.y)
			if is_sand(foot):
				tread(foot, way, _foot > 0.0)
			_last = at
	_wash(delta)


## True where a boot at `at` leaves its print: low by the sea, or on sand among higher rocks.
func is_sand(at: Vector3) -> bool:
	if at.y < SAND_TOP:
		return true
	return floor_at.is_valid() and floor_at.call(at) == SOUND


## Leaves the print of a boot at `at`, walking towards `way` (x, z).
func tread(at: Vector3, way: Vector2, right: bool) -> void:
	# Near the water line the sand is firm and keeps the nails of the sole.
	var wet := at.y - sea.level < 0.17
	var heading := atan2(way.x, -way.y) + (TOES_OUT if right else -TOES_OUT)
	var whole := 1.0 if right else 1.0 + LEFT_FOOT
	_prints.append(Vector4(at.x, at.z, heading, -whole if wet else whole))
	_heights.append(at.y)
	if _prints.size() > KEPT:
		_prints.remove_at(0)
		_heights.remove_at(0)
	_tell()


## How many prints are still to be seen.
func prints_left() -> int:
	return _prints.size()


func _wash(delta: float) -> void:
	var changed := false
	for i in range(_prints.size() - 1, -1, -1):
		var print_now := _prints[i]
		var top := sea.surface_at(Vector3(print_now.x, _heights[i], print_now.y))
		if is_nan(top) or top < _heights[i] + 0.004:
			continue
		var foot := LEFT_FOOT if absf(print_now.w) > 1.5 else 0.0
		var left := absf(print_now.w) - foot - WASHED * delta
		changed = true
		if left <= 0.0:
			_prints.remove_at(i)
			_heights.remove_at(i)
		else:
			print_now.w = signf(print_now.w) * (left + foot)
			_prints[i] = print_now
	if changed:
		_tell()


func _tell() -> void:
	var said := _prints.duplicate()
	said.resize(KEPT)
	material.set_shader_parameter(&"prints", said)
	material.set_shader_parameter(&"print_count", _prints.size())
	material.set_shader_parameter(&"print_box", box_of(_prints))


## x, z of the two corners of the ground that `these` prints can touch.
static func box_of(these: PackedVector4Array) -> Vector4:
	var low := Vector2.INF
	var high := -Vector2.INF
	for one in these:
		low = low.min(Vector2(one.x, one.y))
		high = high.max(Vector2(one.x, one.y))
	low -= Vector2.ONE * PRINT_REACH
	high += Vector2.ONE * PRINT_REACH
	return Vector4(low.x, low.y, high.x, high.y)
