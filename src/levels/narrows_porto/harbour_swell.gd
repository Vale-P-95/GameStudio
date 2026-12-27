## The swell of assets/art/shaders/harbour_waves.gdshaderinc worked out for the game: whoever stands
## in the water must find it where it is drawn. The two change together.
class_name HarbourSwell

## Period (s) and heading of the swell, as in the shader.
const PERIOD := 5.5
const WAY := Vector2(0.97, -0.24)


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
