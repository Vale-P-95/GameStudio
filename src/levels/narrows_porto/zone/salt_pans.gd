## The salt pans in their finished look (D-132): rock, four pans, sluices, the sea well
## with its sweep, and what the water moves. High tide comes into the well over a sill, which keeps
## some of it when the sea goes down; from there the brine runs from pan to pan, stronger each time.
## In every pan three clay eggs of different weight hang in a small pit: the more salt there is, the
## more of them float. When all three do, the salt is ready to be raked.
##
## In the salt house the last brine boils in an iron pan. Its fire never goes out while there is
## brine: smoke leaves by the chimney, steam by the louvres in the top of the roof.
##
## The model comes from tools/blender/narrows_porto/zone/saline.py, the numbers from ampliamento.py.
class_name SaltPans
extends FinishedCorner

const DATA := "res://src/levels/narrows_porto/data/saline.json"
const EGGS: Array[String] = ["UovoBianco", "UovoOcra", "UovoRosso"]
const CORD := "Cavo"
const WELL := "AcquaPozzo"
const STONES: Array[String] = ["roccia_saline", "granito_saline", "muro_saline"]
## Half the height of an egg, and where its loop is above its middle (m).
const EGG := 0.127
const LOOP := 0.17
## The stake of the eggs: how far south of the pit, and how high above its water the cords are
## tied (m).
const STAKE_OUT := 0.475
const STAKE_UP := 0.5
## Eggs are this far apart (m), and lie on their side on the bottom (degrees).
const APART := 0.40
const LYING := 68.0
## How fast an egg comes up or goes down (m/s), and how much the ripples lift it (m).
const RISE := 0.12
const BOB := 0.008
## From farther than this eggs and cords are not drawn (m).
const EGGS_SEEN := 28.0

## The flames under the iron pan (m), their strength at one metre and how far they reach (m).
const FLAMES := Vector3(0.50, 0.36, 0.50)
const FIRE_ENERGY := 2.2
const FIRE_RANGE := 7.0
## How far the eye is open, by day and by night, for who looks in from the yard (`RoomFire.eye`).
const EYE_BY_DAY := 0.55
const EYE_BY_NIGHT := 1.35
## The mouth of the chimney and the ridge louvres, as hoods of this radius (m).
const FLUE := 0.42
const LOUVRES := 0.62
## The middle of the boiling brine, and how high its steam climbs under the roof (m, in w).
const BOIL := Vector4(85.15, 2.1, -5.0, 3.6)

## The sea that fills the well.
@export var sea: HarbourSea

var pans: Array[Dictionary] = []
var fire: RoomFire

var _egg_weights: PackedFloat32Array = []
var _eggs: Array[Node3D] = []
var _cords: Array[Node3D] = []
var _stakes: PackedVector3Array = []
var _well: MeshInstance3D
var _sill := 0.0
var _clock := 0.0


func _ready() -> void:
	super()
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	pans.assign(plan["vasche"])
	_egg_weights = PackedFloat32Array(plan["uova"])
	_sill = plan["pozzo"]["soglia"]
	_well = find_child(WELL, true, false)
	_tell_stones()
	_light_the_house(plan["casa"])
	for pan in pans:
		_hang_eggs(pan)
	for title: String in EGGS + [CORD]:
		(find_child(title, true, false) as Node3D).hide()
	set_process(true)


func _process(delta: float) -> void:
	if sun != null:
		super(delta)
		fire.eye = lerpf(EYE_BY_DAY, EYE_BY_NIGHT, dusk(DayNightCycle.sun_height(sun)))
	_clock += delta
	if sea != null:
		_well.position.y = well_level(sea.level, _sill)
	for i in _eggs.size():
		_move_egg(i, delta)


## Where the water stands in the well: with the sea above the sill, at the sill when it goes down.
static func well_level(sea_level: float, sill: float) -> float:
	return maxf(sea_level, sill)


## How much of an egg is under (0..1): all of it when it is heavier than the brine.
static func sunk_share(egg: float, brine: float) -> float:
	return minf(egg / brine, 1.0)


## How far under the surface the middle of an egg floats, for the share of it that is under (m).
static func middle_under(share: float) -> float:
	# A ball of radius 1 with the cap of height h out of the water: h^2 (3 - h) / 4 is the cap.
	var out := 1.0 - share
	var cap := sqrt(out * 4.0 / 3.0)
	for turn in 4:
		cap -= (cap * cap * (3.0 - cap) / 4.0 - out) / maxf(cap * (6.0 - 3.0 * cap) / 4.0, 0.01)
	return EGG * (1.0 - cap)


## How many of the three eggs float in a pan.
func afloat(pan: int) -> int:
	var count := 0
	for egg in _egg_weights:
		count += int(egg < pans[pan]["densita"])
	return count


## Whether the salt of a pan can be raked: all its eggs float.
func is_ready(pan: int) -> bool:
	return afloat(pan) == _egg_weights.size()


## Changes how salty a pan is (kg/l): its eggs go up or down by themselves.
func set_brine(pan: int, density: float) -> void:
	pans[pan]["densita"] = density


## The eggs of a pan, lightest first.
func eggs_of(pan: int) -> Array[Node3D]:
	return _eggs.slice(pan * EGGS.size(), (pan + 1) * EGGS.size())


func _egg_height(i: int) -> float:
	var pan: Dictionary = pans[i / EGGS.size()]
	var share := sunk_share(_egg_weights[i % EGGS.size()], pan["densita"])
	var bottom: float = pan["fondo"] + EGG
	return bottom if share >= 1.0 else maxf(pan["pelo"] - middle_under(share), bottom)


func _hang_eggs(pan: Dictionary) -> void:
	var pit: Array = pan["pozzetto"]
	var middle := Vector3((pit[0] + pit[2]) / 2.0, 0.0, (pit[1] + pit[3]) / 2.0)
	for k in EGGS.size():
		var egg := _copy(EGGS[k])
		egg.position = middle + Vector3((k - 1) * APART, 0.0, (k % 2) * 0.16 - 0.08)
		egg.position.y = _egg_height(_eggs.size())
		_eggs.append(egg)
		_cords.append(_copy(CORD))
		_stakes.append(Vector3(middle.x, pan["pelo"] + STAKE_UP, pit[3] + STAKE_OUT))
		_move_egg(_eggs.size() - 1, 0.0)


func _copy(title: String) -> Node3D:
	var drawn := (find_child(title, true, false) as MeshInstance3D).duplicate() as MeshInstance3D
	drawn.visibility_range_end = EGGS_SEEN
	add_child(drawn)
	return drawn


func _move_egg(i: int, delta: float) -> void:
	var egg := _eggs[i]
	var goal := _egg_height(i)
	var pan: Dictionary = pans[i / EGGS.size()]
	var floats: bool = _egg_weights[i % EGGS.size()] < pan["densita"]
	var still: float = egg.get_meta(&"still", goal)
	still = move_toward(still, goal, RISE * delta)
	egg.set_meta(&"still", still)
	var sway := sin(_clock * 1.7 + i * 2.1) if floats else 0.0
	var lying := 1.0 - smoothstep(0.0, EGG, still - (pan["fondo"] + EGG))
	egg.position.y = still + sway * BOB
	egg.rotation = Vector3(sway * 0.05, i * 1.3, deg_to_rad(LYING) * lying)
	_cords[i].transform = OldMole.hawser_pose(_stakes[i], egg.transform * (Vector3.UP * LOOP))


func _light_the_house(house: Dictionary) -> void:
	fire = RoomFire.new()
	fire.name = "Fire"
	fire.position = _spot(house["fuoco"])
	fire.size = FLAMES
	fire.light_energy = FIRE_ENERGY
	fire.light_range = FIRE_RANGE
	fire.heart_height = 0.22
	fire.stopped_by |= 1
	add_child(fire)
	add_child(_plume("Smoke", _spot(house["camino"]), FLUE))
	# Steam is whiter and thinner than the smoke, and is lost sooner.
	var steam := _plume("Steam", _spot(house["lucerna"]), LOUVRES)
	steam.smoke_color = Color("#DDE2E6")
	steam.density = 1.3
	steam.vanishes = Vector2(0.1, 0.55)
	add_child(steam)
	# What says from the door that the pan is boiling.
	var boil := SmokeColumn.over_fire(BOIL.w)
	boil.name = "Boil"
	boil.position = Vector3(BOIL.x, BOIL.y, BOIL.z)
	boil.density = 0.5
	boil.smoke_color = Color("#DDE2E6")
	boil.climb = 0.9
	boil.wind_carry = 0.05
	boil.curl = 0.12
	boil.open_sky = 0.35
	boil.appears = Vector2(0.02, 0.25)
	boil.vanishes = Vector2(0.55, 1.0)
	boil.seen_from = 40.0
	add_child(boil)


static func _spot(at: Array) -> Vector3:
	return Vector3(at[0], at[1], at[2])


func _plume(title: String, at: Vector3, radius: float) -> SmokeColumn:
	var smoke := SmokeColumn.from_hood(radius)
	smoke.name = title
	smoke.position = at
	smoke.in_front = 0.0
	smoke.density = 6.0
	smoke.smoke_color = Color("#C2C5C8")
	smoke.climb = 1.4
	smoke.appears = Vector2(0.0, 0.05)
	smoke.vanishes = Vector2(0.25, 1.0)
	smoke.curl = 0.35
	smoke.seen_from = 300.0
	return smoke


## The salt crust gathers around the pans: the stone is told where they are.
func _tell_stones() -> void:
	var sides := PackedVector4Array()
	for pan in pans:
		sides.append(Vector4(pan["lati"][0], pan["lati"][1], pan["lati"][2], pan["lati"][3]))
	for title in STONES:
		(load(MATERIALS % title) as ShaderMaterial).set_shader_parameter(&"vasche", sides)
