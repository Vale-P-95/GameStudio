# PROTOTYPE - NOT FOR PRODUCTION
## What lies on the Hollow Plains: dry land, packed earth, golden straw. The first ten places are
## those of GeneriMinuti with other sizes (flakes of clay for the clods, straw for the clover), then
## the stones on top of a heap, the earth of the heap itself and the clumps of dead stalks.
class_name GeneriPiane
extends RefCounted

const F := FormeMinute.Famiglia
const TUTTI: Array[Dictionary] = [
	{name = "sassi grandi", family = 0, cell = 0.5, low = 0.16, high = 0.32, power = 1.2, first = 0, shapes = 14, limit = 27.0, sunk = 0.24, tilt = 0.20, flat = 1.35, dense = 1.0},
	{name = "sassi", family = 0, cell = 0.1, low = 0.05, high = 0.155, power = 1.0, first = 0, shapes = 14, limit = 26.0, sunk = 0.16, tilt = 0.30, flat = 1.35, dense = 0.95},
	{name = "ghiaia", family = 0, cell = 0.04, low = 0.022, high = 0.055, power = 1.1, first = 0, shapes = 14, limit = 16.0, sunk = 0.16, tilt = 0.25, flat = 1.1, dense = 0.95},
	{name = "ghiaino", family = 0, cell = 0.022, low = 0.007, high = 0.018, power = 1.5, first = 0, shapes = 14, limit = 5.0, sunk = 0.16, tilt = 0.20, flat = 0.60, dense = 0.9},
	{name = "scaglie", family = 0, cell = 0.085, low = 0.030, high = 0.085, power = 1.2, first = 22, shapes = 4, limit = 12.0, sunk = 0.05, tilt = 0.10, flat = 0.60, dense = 0.8},
	{name = "corteccia", family = 0, cell = 0.17, low = 0.04, high = 0.15, power = 1.3, first = 18, shapes = 4, limit = 22.0, sunk = 0.03, tilt = 0.14, flat = 0.75, dense = 0.7},
	{name = "rametti", family = 2, cell = 0.34, low = 0.12, high = 0.50, power = 1.0, first = 0, shapes = 8, limit = 26.0, sunk = 0.004, tilt = 0.03, flat = 0.8, dense = 0.8},
	{name = "foglie", family = 1, cell = 0.075, low = 0.050, high = 0.105, power = 1.0, first = 0, shapes = 24, limit = 26.0, sunk = 0.0, tilt = 0.26, flat = 0.55, dense = 0.95},
	{name = "foglie sopra", family = 1, cell = 0.075, low = 0.050, high = 0.105, power = 1.0, first = 0, shapes = 24, limit = 26.0, sunk = 0.0, tilt = 0.50, flat = 0.75, dense = 0.95},
	{name = "paglia", family = 3, cell = 0.115, low = 0.09, high = 0.26, power = 1.0, first = 0, shapes = 10, limit = 20.0, sunk = 0.0, tilt = 0.06, flat = 0.7, dense = 0.85},
	{name = "sassi sul mucchio", family = 0, cell = 0.15, low = 0.08, high = 0.24, power = 1.0, first = 0, shapes = 14, limit = 27.0, sunk = 0.12, tilt = 0.45, flat = 1.3, dense = 0.95},
	{name = "terra del mucchio", family = 0, cell = 0.46, low = 0.92, high = 0.94, power = 1.0, first = 26, shapes = 1, limit = 27.0, sunk = 0.0, tilt = 0.0, flat = 1.0, dense = 1.0},
	{name = "steli secchi", family = 4, cell = 0.27, low = 0.45, high = 1.00, power = 1.0, first = 0, shapes = 8, limit = 26.0, sunk = 0.0, tilt = 0.10, flat = 0.75, dense = 0.9},
]


static func crea() -> GeneriMinuti:
	var made := GeneriMinuti.new()
	made.tutti = TUTTI
	made.forme = [F.SASSI, F.FOGLIE, F.RAMETTI, F.PAGLIA, F.STELI]
	made.passi = [
		Vector4(74, 23, 7, 0), Vector4(95, 34, 10, 0), Vector4(130, 40, 0, 0), Vector4(150, 46, 0, 0), Vector4(260, 90, 0, 0)
	]
	made.ombra = [2, 2, 1, 2, 1]
	made.posti = [
		[2500, 12000, 40000, 70000, 3700], [2000, 12000, 30000, 40000, 2000],
		[400, 2000, 5000, 0, 1000], [800, 6000, 16000, 0, 500], [300, 1500, 3000, 0, 700],
	]
	return made
