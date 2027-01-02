## What the town of the Levante costs: harbour_cost in fixed places, in the scene that has it
## (narrows_town.tscn) or, with `prima`, in the one that does not (narrows_wider.tscn).
##
##   godot --path . --disable-vsync res://tools/godot/town_cost.tscn -- <folder> 2560x1440 insieme
##   [prima] [narrows_noon]
## The places of the harbour of today are measured in both, and must cost the same. Those of the
## town are only in the new one.
extends "res://tools/godot/harbour_cost.gd"

const WITHOUT := "res://src/levels/narrows_porto/zone/narrows_wider.tscn"
const WITH := "res://src/levels/narrows_porto/zone/narrows_town.tscn"
## x, y, z and heading: quay and bridge of the inn, as in harbour_today; head of the old mole, salt
## pans, mill.
const SHARED: Array[Vector4] = [
	QUAY_SPOT,
	Vector4(-12.0, 23.4, -52.0, PI / 2.0),
	Vector4(5.0, 2.6, 59.0, -PI / 2.0),
	Vector4(99.0, 1.25, -2.0, -PI / 2.0),
	Vector4(84.0, 34.0, -75.5, -PI / 2.0),
]
## Places of the plan of the town to stand in.
const TOWN_PLACES: Array[String] = [
	"Ponte del torrente",
	"Molo dei pescatori",
	"Piazza del mercato",
	"Costole",
	"Porta alta",
	"Forgia",
	"Affumicatoio",
	"Bottai",
	"Erborista",
	"Lavatoio",
	"Dogana",
	"Cortile della dogana",
	"Bocca della fogna",
	"Grotta",
	"Scala dei giganti",
	"Cortile d'armi",
	"Casa della marea",
	"Canne della marea",
	"Porta alta, da fuori",
]


func _ready() -> void:
	_scene = WITHOUT if OS.get_cmdline_user_args().has("prima") else WITH
	super()


func _worst_spots() -> Array[Vector4]:
	_found = {"scena": _scene}
	return []


func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	# Their heights are those of the plan: no need to look for the ground.
	spots.assign(SHARED)
	if _scene == WITH:
		for title in TOWN_PLACES:
			var place: Dictionary = _level.data["luoghi"][title]
			var at := NarrowsPorto.point_of(place["punto"])
			spots.append(Vector4(at.x, at.y, at.z, deg_to_rad(place["gradi"])))
	return spots


func _go(light: String, spot: Vector4) -> void:
	_bring_town(spot)
	await super(light, spot)


## As in the game at that place: the whole town, its masses, or nothing.
func _bring_town(spot: Vector4) -> void:
	var level := _level as NarrowsTown
	if level != null:
		level.town.bring(level.town.wanted_at(_place(spot)))
