## What lies on the ground: sizes, how thick, how it rests. Order: larger first, because the small
## ones move out of the way of the big stones.
class_name GeneriMinuti
extends RefCounted

const F := FormeMinute.Famiglia

## cell: side of a cell (m), one thing each. low, high: sizes (m). power: how many more small than
## large. first, shapes: rows of the shape texture. limit: farthest birth (m). sunk: share of the
## height that may be buried. tilt: random lean (rad). flat: lowest height scale. dense: at most
## this share of the cells is full.
const TUTTI: Array[Dictionary] = [
	{name = "sassi grandi", family = F.SASSI, cell = 0.80, low = 0.11, high = 0.26, power = 1.6, first = 0, shapes = 10, limit = 25.0, sunk = 0.16, tilt = 0.10, flat = 0.75, dense = 1.0},
	{name = "sassi", family = F.SASSI, cell = 0.22, low = 0.035, high = 0.10, power = 1.8, first = 0, shapes = 14, limit = 25.0, sunk = 0.13, tilt = 0.12, flat = 0.70, dense = 0.9},
	{name = "ghiaia", family = F.SASSI, cell = 0.06, low = 0.009, high = 0.034, power = 1.7, first = 0, shapes = 14, limit = 25.0, sunk = 0.12, tilt = 0.12, flat = 0.65, dense = 0.9},
	{name = "zolle", family = F.SASSI, cell = 0.13, low = 0.018, high = 0.07, power = 1.5, first = 14, shapes = 4, limit = 20.0, sunk = 0.12, tilt = 0.12, flat = 0.75, dense = 0.8},
	{name = "corteccia", family = F.SASSI, cell = 0.2, low = 0.035, high = 0.11, power = 1.2, first = 18, shapes = 4, limit = 22.0, sunk = 0.03, tilt = 0.10, flat = 0.75, dense = 0.8},
	{name = "rametti", family = F.RAMETTI, cell = 0.36, low = 0.12, high = 0.40, power = 1.0, first = 0, shapes = 8, limit = 25.0, sunk = 0.004, tilt = 0.02, flat = 0.8, dense = 0.8},
	{name = "foglie", family = F.FOGLIE, cell = 0.075, low = 0.055, high = 0.105, power = 1.0, first = 0, shapes = 12, limit = 25.0, sunk = 0.0, tilt = 0.16, flat = 0.55, dense = 0.92},
	{name = "foglie sopra", family = F.FOGLIE, cell = 0.075, low = 0.055, high = 0.11, power = 1.0, first = 0, shapes = 12, limit = 25.0, sunk = 0.0, tilt = 0.26, flat = 0.6, dense = 0.92},
	{name = "trifoglio e muschio", family = F.TRIFOGLI, cell = 0.07, low = 0.045, high = 0.095, power = 1.0, first = 0, shapes = 8, limit = 25.0, sunk = 0.02, tilt = 0.10, flat = 0.6, dense = 0.95},
]

## Pixels under which each coarser mesh takes over, by family.
const PASSI: Array[Vector4] = [
	Vector4(72, 24, 9, 0),
	Vector4(44, 11, 0, 0),
	Vector4(130, 40, 0, 0),
	Vector4(52, 0, 0, 0),
]
## Mesh used in the shadow maps, by family.
const OMBRA: PackedInt32Array = [2, 1, 1, 0]
## Room in the lists: instances of each mesh, by family; then of the shadow.
const POSTI: Array[Array] = [
	[1500, 6000, 24000, 60000, 6000],
	[4000, 30000, 70000, 0, 9000],
	[500, 2500, 6000, 0, 1500],
	[4000, 48000, 0, 0, 5000],
]
