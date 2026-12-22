## Height of the lake waves, the same function as `storybook_water.gdshader`: three deep-water
## waves (speed from their length) turned around the wind, scaled by its strength.
class_name WaterWaves
extends RefCounted

const GRAVITY := 9.81
## [angle from the wind (rad), wavelength (m), amplitude at strength 1 (m)]
const WAVES := [[0.0, 22.0, 0.05], [0.9, 14.0, 0.035], [-1.2, 8.0, 0.015]]


## Offset of the surface at a world (x, z) point at `time` seconds.
static func height(point: Vector2, time: float, wind_dir: Vector2, strength: float) -> float:
	var base := wind_dir.normalized()
	var total := 0.0
	for wave: Array in WAVES:
		var direction := base.rotated(float(wave[0]))
		var k := TAU / float(wave[1])
		total += (
			float(wave[2]) * strength * sin(k * direction.dot(point) - sqrt(GRAVITY * k) * time)
		)
	return total
