## The kitchen gardens of Hollow Plains: one bed of turned earth, four crops, so that two beds
## side by side never look the same. Used by HollowPlainsShapes.
class_name GardenShapes
extends RefCounted

const EARTH := Color("#7A4A30")
const LEAF := Color("#6F7F4A")
const HERB := Color("#7C8F5E")
const PALE_WOOD := Color("#A98C66")
const BOARD := Color("#8E6A45")
const PUMPKIN := Color("#D9822B")
const MARROW := Color("#C9A24F")
const LAVENDER := Color("#8B6BB0")


## Cabbages in rows, some already picked.
static func cabbages(m: BlockoutMesh, s: Vector3) -> void:
	_bed(m, s, 3)
	for row in 3:
		for i in 6:
			if (i * 5 + row * 7) % 9 == 0:
				continue
			var x := (i - 2.5) * s.x / 6.6 + 0.08 * sin(i * 3.0 + row)
			var size := 0.26 + 0.05 * ((i * 2 + row) % 3)
			_leafy(m, Vector3(x, 0.14, (row - 1) * s.z / 3.0), size, LEAF)


## Beans climbing on pairs of crossed poles.
static func beans(m: BlockoutMesh, s: Vector3) -> void:
	_bed(m, s, 2)
	for row in 2:
		var z := (row - 0.5) * s.z * 0.5
		for i in 5:
			var x := (i - 2) * s.x / 5.4
			for lean: float in [-11.0, 11.0]:
				var foot := Vector3(x, 0.8, z + lean * 0.012)
				m.box(foot, Vector3(0.05, 1.6, 0.05), PALE_WOOD, Vector3(lean, 0.0, 0.0))
			for k in 5:
				var at := Vector3(
					x + 0.09 * sin(k * 2.1), 0.3 + k * 0.24, z + 0.12 * cos(k * 2.7 + i)
				)
				var turn := Vector3(k * 25.0, k * 70.0 + i * 30.0, 20.0)
				m.box(at, Vector3(0.3, 0.05, 0.26), LEAF.lightened(0.05 * (k % 4)), turn)
		m.box(Vector3(0.0, 1.5, z), Vector3(s.x * 0.86, 0.05, 0.05), PALE_WOOD)


## Squash running over the bed, orange among wide leaves.
static func squash(m: BlockoutMesh, s: Vector3) -> void:
	_bed(m, s, 1)
	for i in 11:
		var at := Vector3(s.x * 0.44 * sin(i * 2.4), 0.08, s.z * 0.46 * cos(i * 3.7))
		_leafy(m, at, 0.3 + 0.06 * (i % 3), LEAF.darkened(0.1))
		if i % 2 == 0:
			var ripe := PUMPKIN if i % 4 == 0 else MARROW
			var fruit := at + Vector3(0.35, 0.0, -0.2)
			m.cylinder(fruit, 0.13, 0.2, 0.1, ripe)
			m.cylinder(fruit + Vector3.UP * 0.1, 0.2, 0.11, 0.12, ripe.lightened(0.06))


## Herbs in tufts and a row of lavender, one corner left bare.
static func herbs(m: BlockoutMesh, s: Vector3) -> void:
	_bed(m, s, 4)
	for row in 4:
		for i in 9:
			if row == 3 and i > 5:
				continue
			var at := Vector3((i - 4) * s.x / 9.8, 0.12, (row - 1.5) * s.z / 4.0)
			var tall := 0.2 + 0.1 * ((i * 3 + row) % 3)
			var color := LEAF.lightened(0.1) if row % 2 == 0 else HERB
			for k in 3:
				var lean := Vector3(12.0 * sin(k * 2.1), k * 120.0, 14.0)
				m.box(at + Vector3.UP * tall * 0.5, Vector3(0.07, tall, 0.07), color, lean)
				if row == 1:
					var tip := at + Vector3.UP * (tall + 0.05)
					m.box(tip, Vector3(0.07, 0.14, 0.07), LAVENDER, lean)


## Turned earth with uneven edges, ridges and a couple of boards that hold it.
static func _bed(m: BlockoutMesh, s: Vector3, rows: int) -> void:
	m.box(Vector3(0.0, 0.03, 0.0), Vector3(s.x, 0.16, s.z), EARTH, Vector3(0.0, 1.5, 0.0))
	m.box(Vector3(0.1, 0.02, 0.05), Vector3(s.x * 0.93, 0.15, s.z * 1.1), EARTH.darkened(0.08))
	for row in rows:
		var z := (row - (rows - 1) * 0.5) * s.z / rows
		m.gable(Vector3(0.0, 0.08, z), Vector3(s.x * 0.94, 0.12, 0.42), EARTH.lightened(0.05))
	var front := Vector3(-0.3, 0.08, s.z * 0.56)
	m.box(front, Vector3(s.x * 0.7, 0.18, 0.05), BOARD, Vector3(0.0, 3.0, 0.0))
	var side := Vector3(s.x * 0.5, 0.08, 0.1)
	m.box(side, Vector3(0.05, 0.18, s.z * 0.8), BOARD.darkened(0.2), Vector3(0.0, -4.0, 0.0))


## A leafy head: a ring of leaves that open out around the heart.
static func _leafy(m: BlockoutMesh, at: Vector3, size: float, color: Color) -> void:
	for i in 5:
		var turn := i * 72.0 + at.x * 90.0
		var out := Vector3(0.0, 0.0, size * 0.55).rotated(Vector3.UP, deg_to_rad(turn))
		var leaf := Vector3(size * 0.75, 0.03, size)
		var spot := at + out + Vector3.UP * size * 0.45
		m.box(spot, leaf, color.lightened(0.05 * i), Vector3(-38.0, turn, 0.0))
	m.cylinder(at, size * 0.3, size * 0.16, size * 0.7, color.lightened(0.18))
