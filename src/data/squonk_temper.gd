## How shy the squonk of Cedar Deep is, and where and when it weeps. The distances and the
## return on the next dusk come from D-038 (design/mechanics/data/incontri-cedar-deep.json).
class_name SquonkTemper
extends Resource

@export_group("Dusk")
## Hours of the day between which it can be met.
@export var from_hour: float = 18.0
@export var to_hour: float = 21.0
## Places where it weeps, in metres from the middle of the glen (x, z): one each dusk.
@export var spots: PackedVector2Array = []
## How far it strays from its spot while it wanders (m).
@export var wander_radius: float = 2.6

@export_group("Fright")
## Beyond this distance it does not know it is watched (m).
@export var notice_distance: float = 12.0
## Closer than this it dissolves (m).
@export var melt_distance: float = 6.0
## Somebody this fast within the notice distance is running: it dissolves (m/s).
@export var running_speed: float = 5.2
## Slower than this counts as standing still (m/s).
@export var still_speed: float = 0.3
## Fright gained each second: for being near, for each m/s of who comes, for being stared at.
@export var fright_near: float = 0.10
@export var fright_per_speed: float = 0.07
@export var fright_stared_at: float = 0.10
## Fright lost each second when whoever is there keeps still, and more if bowed low.
@export var calm_still: float = 0.14
@export var calm_bowed: float = 0.26
## Fright at which it cowers, at which it calms again, and at which it scuttles away.
@export var cower_at: float = 0.35
@export var calm_at: float = 0.12
## Half angle within which a gaze is felt (degrees).
@export var stare_angle: float = 9.0
## Flights in one dusk before its nerves give way and it dissolves.
@export var flights: int = 1

@export_group("Pace")
## Ground speed of the clips Walk and Run at normal rate, at the size it has in the game.
@export var walk_speed: float = 0.195
@export var run_speed: float = 0.97
## The clip Run is played this much faster in a flight.
@export var flight_rate: float = 1.7
@export var flight_length: float = 7.0
@export var turn_speed: float = 2.4


## True at the hours of dusk.
func is_dusk(hour: float) -> bool:
	return hour >= from_hour and hour < to_hour


## Fright gained (or lost, if negative) in a second by somebody `distance` metres away who
## moves at `speed` m/s, looks at it or not, bowed or not.
func fright_rate(distance: float, speed: float, stared_at: bool, is_bowed: bool) -> float:
	if distance >= notice_distance:
		return -calm_still
	var near := inverse_lerp(notice_distance, melt_distance, distance)
	if speed <= still_speed:
		var stare := fright_stared_at * near if stared_at and not is_bowed else 0.0
		return stare - (calm_bowed if is_bowed else calm_still)
	var rate := fright_near * (0.4 + near) + fright_per_speed * speed
	return rate + (fright_stared_at if stared_at else 0.0)


## True when it cannot bear it: too near, or running at it.
func dissolves(distance: float, speed: float) -> bool:
	if distance < melt_distance:
		return true
	return distance < notice_distance and speed >= running_speed
