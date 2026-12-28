## The swell of assets/art/shaders/harbour_waves.gdshaderinc worked out for the game: whoever stands
## in the water must find it where it is drawn. The two change together.
class_name HarbourSwell

## Period (s) and heading of the swell, as in the shader.
const PERIOD := 5.5
const WAY := Vector2(0.97, -0.24)
## The short waves, as CHOP in harbour_sea.gdshader: heading from the wind (rad), length and
## height (m).
const CHOP: Array[Vector3] = [
	Vector3(0.25, 7.3, 0.022),
	Vector3(-0.6, 4.7, 0.014),
	Vector3(0.95, 3.1, 0.009),
	Vector3(-1.3, 2.1, 0.006)
]


## Turns of the swell at a point: whole at the crest. `here` is the map there: when the swell comes
## (r), how high it is (g), the bed (a).
static func turns(at: Vector2, here: Color, time: float) -> float:
	var bend := sin(at.x * 0.031 - at.y * 0.052) * 0.05 + sin(at.y * 0.023 + at.x * 0.013) * 0.07
	return (time - here.r) / PERIOD + bend


## Height of the swell over the still sea (m); `size` is half its height out at sea.
static func height(at: Vector2, here: Color, time: float, level: float, size: float) -> float:
	var turn := turns(at, here, time)
	var along := at.dot(Vector2(-WAY.y, WAY.x))
	var group := (
		0.78 + 0.22 * sin(turn * 0.9 + along * 0.06) * cos(turn * 0.37 - along * 0.035 + 1.0)
	)
	var high := here.g * size * group
	var steep := clampf(high / maxf(maxf(level - here.a, 0.0) * 0.4, 0.05), 0.0, 1.0)
	var angle := fposmod(turn, 1.0) * TAU
	angle += steep * (0.5 * sin(angle) + 0.45 * cos(angle))
	return high * cos(angle)


## Height of the short waves (m) with the wind blowing toward `wind`, as hard as `force`.
static func chop(
	at: Vector2, here: Color, time: float, level: float, wind: Vector2, force := 1.0
) -> float:
	var share := smoothstep(0.02, 0.9, level - here.a) * lerpf(0.35, 1.0, clampf(here.g, 0.0, 1.0))
	var sum := 0.0
	for i in CHOP.size():
		var k := TAU / CHOP[i].y
		var way := wind.normalized().rotated(CHOP[i].x)
		sum += CHOP[i].z * sin(k * way.dot(at) - sqrt(9.81 * k) * time + i * 1.7)
	return sum * share * force


## How hard a thing afloat pushes the water away while it goes up or down at `speed` (m/s).
static func push_of(speed: float) -> float:
	return clampf(0.05 + absf(speed) * 0.7, 0.0, 0.3)
