## The smoke of a fire that never stops, as a film of a real simulation instead of a heap of puffs:
## hot air that rolls, stretches and tears while it climbs. Lit by every lamp from its true side
## like [SixWaySmoke], bent by the same wind as the leaves, and only one or two layers to blend.
## The films are made by tools/vfx/make_smoke_column.py.
##
## [codeblock]
## add_child(SmokeColumn.over_fire(5.5))
## add_child(SmokeColumn.from_hood(1.02))
## [/codeblock]
class_name SmokeColumn
extends MeshInstance3D

const SHADER := preload("res://assets/art/shaders/smoke_column.gdshader")
const FIRE: Array[TextureLayered] = [
	preload("res://assets/art/textures/vfx/smoke_fire_a.png"),
	preload("res://assets/art/textures/vfx/smoke_fire_b.png"),
	preload("res://assets/art/textures/vfx/smoke_fire_m.png"),
]
const VENT: Array[TextureLayered] = [
	preload("res://assets/art/textures/vfx/smoke_vent_a.png"),
	preload("res://assets/art/textures/vfx/smoke_vent_b.png"),
	preload("res://assets/art/textures/vfx/smoke_vent_m.png"),
]
## The moves between two moments and the moments a second of the two films: the tool prints them.
const FIRE_REACH := Vector2(0.0380, 0.0461)
const FIRE_RATE := 16.0
const VENT_REACH := Vector2(0.0100, 0.0148)
const VENT_RATE := 12.0
## The radius of the hood in the film of the vent (m).
const FILMED_HOOD := 0.98
## The height of the film of the fire (m), and the share of it that is skipped: the flames already
## roll the smoke that leaves them, the film starts from still air.
const FILMED_CLIMB := 6.4
const STILL := 0.3
## Pieces of the ribbon from its foot to its top: enough for a smooth bend.
const STEPS := 24
## The strongest storm is about three times the usual wind.
const STORM := 3.0

static var _ribbon: ArrayMesh

## Width and height of the film (m).
@export var extent := Vector2(2.0, 6.4)
## How much smoke there is: at 2 it hides as two columns one behind the other.
@export_range(0.0, 8.0) var density := 1.0
@export var smoke_color := Color("#C9C9C9")
## The part of the film that is shown, from its foot.
@export var span := Vector2(0.0, 1.0)
@export_group("Shape")
## Share of the width left at the top, where the air is drawn into a hole.
@export var throat := 1.0
@export var narrows := Vector2(0.5, 0.95)
## Shares of the height in which the smoke appears, and in which it is lost in the air.
@export var appears := Vector2(0.0, 0.3)
@export var vanishes := Vector2(0.5, 1.0)
## Metres the foot stands nearer to the eye than its source: in front of a hood.
@export var in_front := 0.0
@export_group("Motion")
## How fast it climbs (m/s), and the speed the usual wind gives it (m/s).
@export var climb := 2.0
@export var wind_carry := 0.8
## How far the top wanders (m).
@export var curl := 0.3
@export_group("Light")
## Share of the light of the sky that gets here: less under a roof.
@export_range(0.0, 1.0) var open_sky := 1.0
## How sharply the shadows of things fall on it: out in the open they get lost inside it.
@export_range(0.0, 1.0) var shadows := 1.0
@export_group("Reach")
## Beyond this it is not drawn (m).
@export var seen_from := 140.0

var _film := FIRE
var _reach := FIRE_REACH
var _rate := FIRE_RATE


## The column between a fire and the hole in the roof, `height` metres above its foot.
static func over_fire(height := 5.5) -> SmokeColumn:
	var smoke := SmokeColumn.new()
	smoke.extent = Vector2(2.0, height)
	smoke.span = Vector2(STILL, minf(STILL + height / FILMED_CLIMB, 1.0))
	return smoke


## The plume that comes out all around a hood `radius` metres wide and joins again above it.
static func from_hood(radius := 1.02) -> SmokeColumn:
	var smoke := SmokeColumn.new()
	smoke.extent = Vector2(6.4, 12.0) * (radius / FILMED_HOOD)
	smoke.in_front = radius
	smoke.shadows = 0.0
	smoke._film = VENT
	smoke._reach = VENT_REACH
	smoke._rate = VENT_RATE
	return smoke


func _ready() -> void:
	mesh = _strip()
	material_override = look()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = seen_from
	custom_aabb = reach()


## The box that holds the smoke in a storm from any side: the ribbon is laid out in the shader,
## where the engine cannot see it.
func reach() -> AABB:
	var blown := wind_carry * STORM * 1.35 * extent.y / climb
	var side := extent.x * 0.5 + curl + in_front + blown
	return AABB(Vector3(-side, -0.5, -side), Vector3(side * 2.0, extent.y + 1.0, side * 2.0))


## The material of the ribbon, from the values above.
func look() -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	# Over the clouds and the sheet of the sea, which are larger than it and seem nearer.
	paint.render_priority = 1
	var values := {
		"sheet_a": _film[0],
		"sheet_b": _film[1],
		"sheet_m": _film[2],
		"reach": _reach,
		"rate": _rate,
		"density": density,
		"extent": extent,
		"span": span,
		"throat": throat,
		"narrows": narrows,
		"appears": appears,
		"vanishes": vanishes,
		"in_front": in_front,
		"climb": climb,
		"wind_carry": wind_carry,
		"curl": curl,
		"smoke_color": smoke_color,
		"open_sky": open_sky,
		"shadows": shadows,
	}
	for key: String in values:
		paint.set_shader_parameter(key, values[key])
	return paint


## A ribbon one wide and one tall, cut into STEPS; its UVs run down, like the film.
static func _strip() -> ArrayMesh:
	if _ribbon != null:
		return _ribbon
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	var triangles := PackedInt32Array()
	for i in STEPS + 1:
		var share := float(i) / STEPS
		for side: float in [0.0, 1.0]:
			points.append(Vector3(side - 0.5, share, 0.0))
			uvs.append(Vector2(side, 1.0 - share))
		if i < STEPS:
			var at := i * 2
			triangles.append_array([at, at + 2, at + 1, at + 1, at + 2, at + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = triangles
	_ribbon = ArrayMesh.new()
	_ribbon.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return _ribbon
