# PROTOTYPE - NOT FOR PRODUCTION
## What lies on the Hollow Plains: dry land, packed earth, golden straw. The same ten places of
## GeneriMinuti with other sizes, flakes of clay for the clods and straw for the clover.
class_name GeneriPiane
extends RefCounted

const F := FormeMinute.Famiglia
const TUTTI: Array[Dictionary] = [
	{name = "sassi grandi", family = 0, cell = 0.72, low = 0.10, high = 0.26, power = 1.6, first = 0, shapes = 14, limit = 28.0, sunk = 0.24, tilt = 0.16, flat = 0.75, dense = 1.0},
	{name = "sassi", family = 0, cell = 0.155, low = 0.038, high = 0.12, power = 1.25, first = 0, shapes = 14, limit = 28.0, sunk = 0.20, tilt = 0.20, flat = 0.80, dense = 0.9},
	{name = "ghiaia", family = 0, cell = 0.048, low = 0.017, high = 0.052, power = 1.25, first = 0, shapes = 14, limit = 20.0, sunk = 0.18, tilt = 0.22, flat = 0.80, dense = 0.9},
	{name = "ghiaino", family = 0, cell = 0.020, low = 0.006, high = 0.017, power = 1.6, first = 0, shapes = 14, limit = 7.0, sunk = 0.16, tilt = 0.20, flat = 0.60, dense = 0.9},
	{name = "scaglie", family = 0, cell = 0.085, low = 0.030, high = 0.085, power = 1.2, first = 22, shapes = 4, limit = 16.0, sunk = 0.05, tilt = 0.10, flat = 0.60, dense = 0.8},
	{name = "corteccia", family = 0, cell = 0.17, low = 0.04, high = 0.15, power = 1.3, first = 18, shapes = 4, limit = 22.0, sunk = 0.03, tilt = 0.14, flat = 0.75, dense = 0.7},
	{name = "rametti", family = 2, cell = 0.34, low = 0.12, high = 0.50, power = 1.0, first = 0, shapes = 8, limit = 28.0, sunk = 0.004, tilt = 0.03, flat = 0.8, dense = 0.8},
	{name = "foglie", family = 1, cell = 0.075, low = 0.045, high = 0.095, power = 1.0, first = 0, shapes = 24, limit = 26.0, sunk = 0.0, tilt = 0.22, flat = 0.55, dense = 0.9},
	{name = "foglie sopra", family = 1, cell = 0.080, low = 0.045, high = 0.095, power = 1.0, first = 0, shapes = 24, limit = 26.0, sunk = 0.0, tilt = 0.42, flat = 0.75, dense = 0.9},
	{name = "paglia", family = 3, cell = 0.105, low = 0.07, high = 0.24, power = 1.0, first = 0, shapes = 10, limit = 24.0, sunk = 0.0, tilt = 0.06, flat = 0.7, dense = 0.85},
]


static func crea() -> GeneriMinuti:
	var made := GeneriMinuti.new()
	made.tutti = TUTTI
	made.forme = [F.SASSI, F.FOGLIE, F.RAMETTI, F.PAGLIA]
	made.passi = [Vector4(72, 24, 9, 0), Vector4(95, 34, 10, 0), Vector4(130, 40, 0, 0), Vector4(150, 46, 0, 0)]
	made.ombra = [2, 2, 1, 2]
	made.posti = [
		[1500, 8000, 30000, 70000, 7000], [2000, 12000, 30000, 40000, 6000],
		[400, 2000, 5000, 0, 1500], [800, 8000, 30000, 0, 3000],
	]
	return made
