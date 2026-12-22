## Blockout shapes of the Hollow Plains objects at true scale, after the concept
## `assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg`: the
## small things around the houses (the buildings are pieces of the Blender kit). Front is +Z,
## origin on the ground at the centre. Each builder gets the size from the object catalogue
## (data/hollow_plains_objects.json); a kind with a `kit` or `model` does not use these shapes.
class_name HollowPlainsShapes
extends RefCounted

const STONE := Color("#A79A84")
const DARK_STONE := Color("#857A68")
const TURF := Color("#A9A052")
const THATCH := Color("#C9A24F")
const BEAM := Color("#6B4A30")
const PLANK := Color("#8E6A45")
const PALE_WOOD := Color("#A98C66")
const EARTH := Color("#7A4A30")
const CLAY := Color("#B5683A")
const BONE := Color("#E4DAC2")
const CLOTH := Color("#8FA3B5")
const BRONZE := Color("#A97C35")
const LEAF := Color("#6F7F4A")
const SHADE := Color("#3A2C22")


## The mesh of a shape name, or null when the name is unknown.
static func build(shape: String, size: Vector3) -> ArrayMesh:
	var method := "_%s" % shape
	var mesh := BlockoutMesh.new()
	var builders: Dictionary = {
		"_pen": _pen,
		"_furrows": _furrows,
		"_bale": _bale,
		"_plough": _plough,
		"_table": _table,
		"_loom": _loom,
		"_washing_line": _washing_line,
		"_woodpile": _woodpile,
		"_pot": _pot,
		"_basket": _basket,
		"_barrel": _barrel,
		"_rubble": _rubble,
		"_shrine": _shrine,
		"_bones": _bones,
		"_bridge": _bridge,
		"_garden_plot": _garden_plot,
	}
	if not builders.has(method):
		return null
	(builders[method] as Callable).call(mesh, size)
	return mesh.commit()


## A square pen of posts and rails, its gate open on the front.
static func _pen(m: BlockoutMesh, s: Vector3) -> void:
	for side in 4:
		var turn := 90.0 * side
		var basis := Basis(Vector3.UP, deg_to_rad(turn))
		var modules := int(s.x / 2.5)
		for i in modules:
			if side == 0 and i == modules / 2:
				continue
			var x := (float(i) + 0.5) * s.x / modules - s.x * 0.5
			_rails(m, basis, Vector3(x, 0.0, s.z * 0.5), s.x / modules, s.y, turn)


static func _rails(
	m: BlockoutMesh, basis: Basis, at: Vector3, length: float, height: float, turn: float
) -> void:
	var post := basis * (at + Vector3(-length * 0.5, height * 0.5 - 0.3, 0.0))
	m.box(post, Vector3(0.18, height + 0.7, 0.18), BEAM, Vector3(2.0, turn, 3.0))
	for y: float in [0.42, 0.82]:
		var rail := basis * (at + Vector3(0.0, height * y, 0.0))
		m.box(
			rail, Vector3(length + 0.2, 0.13, 0.08), PALE_WOOD, Vector3(0.0, turn, 2.5 * (y - 0.6))
		)


## Ploughed ridges along X, one every 1.2 m.
static func _furrows(m: BlockoutMesh, s: Vector3) -> void:
	var rows := int(s.z / 1.2)
	for i in rows:
		var z := (float(i) + 0.5) * s.z / rows - s.z * 0.5
		var color := EARTH if i % 2 == 0 else EARTH.lightened(0.05)
		m.gable(Vector3(0.0, -0.08, z), Vector3(s.x, s.y + 0.08, 0.95), color)


static func _bale(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, s.y * 0.5 - 0.03, 0.0), s, THATCH, Vector3(0.0, 0.0, 2.0))
	for x: float in [-0.25, 0.25]:
		m.box(Vector3(x * s.x, s.y * 0.5, 0.0), Vector3(0.05, s.y + 0.06, s.z + 0.05), BEAM)


static func _plough(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.5, 0.0), Vector3(s.x, 0.16, 0.16), BEAM, Vector3(0.0, 0.0, 8.0))
	m.box(Vector3(-0.35, 0.22, 0.05), Vector3(0.8, 0.45, 0.06), SHADE, Vector3(0.0, 18.0, -14.0))
	for side: float in [-1.0, 1.0]:
		var handle := Vector3(-s.x * 0.45, 0.85, side * 0.25)
		m.box(handle, Vector3(1.1, 0.09, 0.09), PLANK, Vector3(0.0, side * 14.0, -38.0))


static func _table(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, s.y, 0.0), Vector3(s.x, 0.1, s.z * 0.45), PLANK)
	for x: float in [-0.38, 0.38]:
		for tilt: float in [-24.0, 24.0]:
			var leg := Vector3(x * s.x, s.y * 0.48, 0.0)
			m.box(leg, Vector3(0.12, s.y * 1.05, 0.12), BEAM, Vector3(tilt, 0.0, 0.0))
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(0.0, 0.44, side * s.z * 0.42), Vector3(s.x * 0.92, 0.08, 0.32), PLANK)
		for x: float in [-0.35, 0.35]:
			m.box(Vector3(x * s.x, 0.2, side * s.z * 0.42), Vector3(0.1, 0.42, 0.28), BEAM)
	m.cylinder(Vector3(-0.5, s.y + 0.05, 0.1), 0.1, 0.13, 0.22, CLAY)
	m.cylinder(Vector3(0.3, s.y + 0.05, -0.08), 0.16, 0.12, 0.1, PALE_WOOD)
	m.cylinder(Vector3(0.75, s.y + 0.05, 0.12), 0.14, 0.08, 0.12, THATCH.darkened(0.2))


static func _loom(m: BlockoutMesh, s: Vector3) -> void:
	for side: float in [-1.0, 1.0]:
		var post := Vector3(side * s.x * 0.46, s.y * 0.5, 0.0)
		m.box(post, Vector3(0.14, s.y, 0.14), BEAM)
		m.box(Vector3(side * s.x * 0.46, 0.08, 0.0), Vector3(0.14, 0.16, s.z), BEAM)
	for y: float in [0.3, 0.97]:
		m.box(Vector3(0.0, s.y * y, 0.0), Vector3(s.x, 0.12, 0.12), PLANK)
	m.box(Vector3(0.0, s.y * 0.47, 0.0), Vector3(s.x * 0.8, s.y * 0.34, 0.04), CLAY)
	for i in 14:
		var x := (float(i) / 13.0 - 0.5) * s.x * 0.78
		m.box(Vector3(x, s.y * 0.8, 0.0), Vector3(0.02, s.y * 0.34, 0.02), BONE)
	m.box(Vector3(0.12, s.y * 0.65, 0.07), Vector3(0.34, 0.06, 0.07), PALE_WOOD)


static func _washing_line(m: BlockoutMesh, s: Vector3) -> void:
	for side: float in [-1.0, 1.0]:
		var post := Vector3(side * s.x * 0.5, s.y * 0.5 - 0.2, 0.0)
		m.box(post, Vector3(0.13, s.y + 0.4, 0.13), BEAM, Vector3(0.0, 0.0, side * -3.0))
	m.box(Vector3(0.0, s.y * 0.92, 0.0), Vector3(s.x, 0.03, 0.03), PALE_WOOD)
	var colors := [CLOTH, BONE, CLAY.lightened(0.2), BONE.darkened(0.1), CLOTH.darkened(0.15)]
	for i in colors.size():
		var h := 0.6 + 0.16 * float(i % 3)
		var x := (float(i) - 2.0) * s.x * 0.17
		m.box(Vector3(x, s.y * 0.91 - h * 0.5, 0.0), Vector3(0.62, h, 0.03), colors[i])


static func _woodpile(m: BlockoutMesh, s: Vector3) -> void:
	var r := 0.13
	for row in 4:
		for i in 7 - row:
			var x := (float(i) - (6.0 - row) * 0.5) * r * 2.05
			var color := PLANK if (i + row) % 3 else PALE_WOOD
			m.cylinder(
				Vector3(x, r + row * r * 1.75, -s.z * 0.5),
				r,
				r,
				s.z,
				color,
				Vector3(90.0, 0.0, 0.0)
			)


static func _pot(m: BlockoutMesh, s: Vector3) -> void:
	m.cylinder(Vector3.ZERO, s.x * 0.32, s.x * 0.5, s.y * 0.55, CLAY)
	m.cylinder(Vector3(0.0, s.y * 0.55, 0.0), s.x * 0.5, s.x * 0.3, s.y * 0.3, CLAY)
	m.cylinder(Vector3(0.0, s.y * 0.85, 0.0), s.x * 0.36, s.x * 0.4, s.y * 0.15, CLAY.darkened(0.2))


static func _basket(m: BlockoutMesh, s: Vector3) -> void:
	m.cylinder(Vector3.ZERO, s.x * 0.38, s.x * 0.5, s.y, BEAM.lightened(0.12))
	m.cylinder(Vector3(0.0, s.y, 0.0), s.x * 0.42, s.x * 0.36, 0.02, SHADE)


static func _barrel(m: BlockoutMesh, s: Vector3) -> void:
	for half in 2:
		var low := s.x * (0.42 if half == 0 else 0.5)
		var high := s.x * (0.5 if half == 0 else 0.42)
		m.cylinder(Vector3(0.0, s.y * 0.5 * half, 0.0), low, high, s.y * 0.5, PLANK)
	for y: float in [0.15, 0.8]:
		m.cylinder(Vector3(0.0, s.y * y, 0.0), s.x * 0.49, s.x * 0.49, 0.06, SHADE)


static func _rubble(m: BlockoutMesh, s: Vector3) -> void:
	for i in 9:
		var angle := i * 2.4
		var reach := s.x * 0.5 * sqrt(float(i) / 9.0)
		var side := s.y * (1.0 - 0.07 * i)
		var at := Vector3(cos(angle) * reach, side * 0.3, sin(angle) * reach)
		var turn := Vector3(i * 17.0, i * 53.0, i * 11.0)
		var color := STONE if i % 2 else DARK_STONE
		m.box(at, Vector3(side * 1.2, side * 0.8, side), color, turn)


static func _shrine(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.1, 0.0), Vector3(s.x, 0.6, s.z), STONE)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(side * s.x * 0.38, s.y * 0.55, 0.0), Vector3(0.12, s.y * 0.7, 0.12), BEAM)
	m.gable(Vector3(0.0, s.y * 0.85, 0.0), Vector3(s.x * 1.15, s.y * 0.25, s.z * 1.1), TURF)
	m.cylinder(Vector3(0.0, s.y * 0.55, 0.0), 0.13, 0.06, 0.2, BRONZE)


static func _bones(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.16, 0.0), Vector3(s.x * 0.7, 0.08, 0.09), BONE, Vector3(0.0, 0.0, 4.0))
	for i in 6:
		var x := (float(i) / 5.0 - 0.5) * s.x * 0.5
		for side: float in [-1.0, 1.0]:
			var rib := Vector3(x, 0.24, side * 0.2)
			m.box(rib, Vector3(0.04, 0.42, 0.05), BONE, Vector3(side * 28.0, 0.0, 0.0))
	m.box(Vector3(s.x * 0.45, 0.15, 0.05), Vector3(0.36, 0.22, 0.2), BONE, Vector3(0.0, 25.0, -8.0))


static func _bridge(m: BlockoutMesh, s: Vector3) -> void:
	var planks := int(s.x / 0.4)
	for i in planks:
		var x := (float(i) + 0.5) * s.x / planks - s.x * 0.5
		m.box(Vector3(x, 0.0, 0.0), Vector3(0.36, 0.12, s.z), PLANK if i % 3 else PALE_WOOD)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(0.0, -0.18, side * s.z * 0.4), Vector3(s.x + 0.6, 0.26, 0.26), BEAM)


## Three rows of cabbages and herbs.
static func _garden_plot(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.05, 0.0), Vector3(s.x, 0.2, s.z), EARTH)
	for row in 3:
		for i in 7:
			var x := (float(i) - 3.0) * s.x / 7.5
			var z := (float(row) - 1.0) * s.z * 0.3
			var tall := s.y - 0.16 - 0.06 * ((i + row) % 3)
			var leaf := LEAF.lightened(0.06 * ((i * row) % 3))
			m.cylinder(Vector3(x, 0.12, z), 0.2, 0.05, tall, leaf)
