# PROTOTYPE - NOT FOR PRODUCTION
## What lies on the ground: sizes, how thick, how it rests. Order: larger first, because the small
## ones move out of the way of the big stones.
class_name GeneriMinuti
extends RefCounted

## The same tables as they are used: another project changes them (gioco/generi_piane.gd).
var tutti: Array[Dictionary] = TUTTI
var passi: Array[Vector4] = PASSI
var ombra: PackedInt32Array = OMBRA
var posti: Array[Array] = POSTI
## Net of shapes of each of the four families.
var forme: PackedInt32Array = [F.SASSI, F.FOGLIE, F.RAMETTI, F.TRIFOGLI]

const F := FormeMinute.Famiglia

## cell: side of a cell (m), one thing each. low, high: sizes (m). power: how many more small than
## large. first, shapes: rows of the shape texture. limit: farthest birth (m). sunk: share of the
## height that may be buried. tilt: random lean (rad). flat: lowest height scale. dense: at most
## this share of the cells is full.
const TUTTI: Array[Dictionary] = [
	{name = "sassi grandi", family = F.SASSI, cell = 0.80, low = 0.13, high = 0.38, power = 1.5, first = 0, shapes = 10, limit = 30.0, sunk = 0.27, tilt = 0.16, flat = 0.70, dense = 1.0},
	{name = "sassi", family = F.SASSI, cell = 0.17, low = 0.035, high = 0.12, power = 1.9, first = 0, shapes = 14, limit = 28.0, sunk = 0.22, tilt = 0.18, flat = 0.65, dense = 0.9},
	{name = "ghiaia", family = F.SASSI, cell = 0.042, low = 0.015, high = 0.052, power = 1.7, first = 0, shapes = 14, limit = 22.0, sunk = 0.18, tilt = 0.20, flat = 0.60, dense = 0.9},
	{name = "ghiaino", family = F.SASSI, cell = 0.018, low = 0.006, high = 0.018, power = 1.6, first = 0, shapes = 14, limit = 7.0, sunk = 0.14, tilt = 0.20, flat = 0.60, dense = 0.9},
	{name = "zolle", family = F.SASSI, cell = 0.13, low = 0.018, high = 0.07, power = 1.5, first = 14, shapes = 4, limit = 20.0, sunk = 0.18, tilt = 0.12, flat = 0.75, dense = 0.8},
	{name = "corteccia", family = F.SASSI, cell = 0.17, low = 0.05, high = 0.21, power = 1.1, first = 18, shapes = 4, limit = 25.0, sunk = 0.02, tilt = 0.14, flat = 0.75, dense = 0.85},
	{name = "rametti", family = F.RAMETTI, cell = 0.34, low = 0.16, high = 0.62, power = 1.0, first = 0, shapes = 8, limit = 30.0, sunk = 0.004, tilt = 0.03, flat = 0.8, dense = 0.9},
	{name = "foglie", family = F.FOGLIE, cell = 0.070, low = 0.050, high = 0.105, power = 1.0, first = 0, shapes = 24, limit = 30.0, sunk = 0.0, tilt = 0.22, flat = 0.55, dense = 0.92},
	{name = "foglie sopra", family = F.FOGLIE, cell = 0.075, low = 0.050, high = 0.11, power = 1.0, first = 0, shapes = 24, limit = 30.0, sunk = 0.0, tilt = 0.42, flat = 0.75, dense = 0.92},
	{name = "trifoglio e fili", family = F.TRIFOGLI, cell = 0.031, low = 0.040, high = 0.085, power = 1.0, first = 0, shapes = 10, limit = 12.0, sunk = 0.02, tilt = 0.14, flat = 0.55, dense = 0.95},
]

## Pixels under which each coarser mesh takes over, by family.
const PASSI: Array[Vector4] = [
	Vector4(72, 24, 9, 0),
	Vector4(95, 34, 10, 0),
	Vector4(130, 40, 0, 0),
	Vector4(150, 46, 0, 0),
]
## Mesh used in the shadow maps, by family.
const OMBRA: PackedInt32Array = [2, 2, 1, 2]
## Room in the lists: instances of each mesh, by family; then of the shadow.
const POSTI: Array[Array] = [
	[1500, 8000, 30000, 90000, 7000],
	[2500, 20000, 50000, 70000, 9000],
	[600, 3000, 7000, 0, 2000],
	[1500, 14000, 60000, 0, 5000],
]
