## Blockout shapes of the Hollow Plains objects at true scale, after the concept
## `assets/art/concept/environments/hollow-plains-emptied-village-concept.jpg`: low stone and
## plaster houses with turf roofs, open plank doors, chimneys. Front is +Z, origin on the
## ground at the centre. Each builder gets the size from the object catalogue
## (data/hollow_plains_objects.json); a kind with a `model` there does not use these shapes.
class_name HollowPlainsShapes
extends RefCounted

const PLASTER := Color("#D9C6A0")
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
const SHADE := Color("#3A2C22")
## Walls go this far below the ground, so no gap opens on uneven land.
const FOOTING := 0.8
const WALL := 0.4
const DOOR := Vector2(1.2, 2.05)
## Roof overhang past the wall line; more than this and the low eaves stop a standing player.
const EAVES := 0.5
## Lowest wall that still leaves headroom at the door (m).
const MIN_WALL := 2.45


## The mesh of a shape name, or null when the name is unknown.
static func build(shape: String, size: Vector3) -> ArrayMesh:
	var method := "_%s" % shape
	var mesh := BlockoutMesh.new()
	var builders: Dictionary = {
		"_house": _house,
		"_long_house": _long_house,
		"_hall": _hall,
		"_granary": _granary,
		"_ruin": _ruin,
		"_hay_shed": _hay_shed,
		"_windmill": _windmill,
		"_forge": _forge,
		"_watchtower": _watchtower,
		"_tower": _tower,
		"_ruin_wall": _ruin_wall,
		"_pen": _pen,
		"_fence": _fence,
		"_furrows": _furrows,
		"_scarecrow": _scarecrow,
		"_haystack": _haystack,
		"_bale": _bale,
		"_plough": _plough,
		"_signpost": _signpost,
		"_table": _table,
		"_loom": _loom,
		"_washing_line": _washing_line,
		"_woodpile": _woodpile,
		"_trough": _trough,
		"_pot": _pot,
		"_basket": _basket,
		"_barrel": _barrel,
		"_stone": _stone,
		"_rubble": _rubble,
		"_shrine": _shrine,
		"_bones": _bones,
		"_hatch": _hatch,
		"_bridge": _bridge,
	}
	if not builders.has(method):
		return null
	(builders[method] as Callable).call(mesh, size)
	return mesh.commit()


## Four walls with a doorway in the front one (at `door_x`) and an open plank door.
static func _walls(m: BlockoutMesh, w: float, d: float, h: float, door_x: float, c: Color) -> void:
	var full := h + FOOTING
	var y := h * 0.5 - FOOTING * 0.5
	m.box(Vector3(0.0, y, -d * 0.5), Vector3(w, full, WALL), c)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(side * w * 0.5, y, 0.0), Vector3(WALL, full, d + WALL), c)
	var left := door_x - DOOR.x * 0.5 + w * 0.5
	var right := w * 0.5 - door_x - DOOR.x * 0.5
	m.box(Vector3(-w * 0.5 + left * 0.5, y, d * 0.5), Vector3(left, full, WALL), c)
	m.box(Vector3(w * 0.5 - right * 0.5, y, d * 0.5), Vector3(right, full, WALL), c)
	var above := h - DOOR.y
	m.box(Vector3(door_x, h - above * 0.5, d * 0.5), Vector3(DOOR.x, above, WALL), c)
	m.box(Vector3(door_x, -FOOTING * 0.5, d * 0.5), Vector3(DOOR.x, FOOTING + 0.1, 0.9), STONE)
	# Door frame, then the leaf swung outwards.
	for side: float in [-1.0, 1.0]:
		var post := Vector3(door_x + side * DOOR.x * 0.5, DOOR.y * 0.5, d * 0.5 + 0.05)
		m.box(post, Vector3(0.16, DOOR.y, WALL + 0.12), BEAM)
	m.box(Vector3(door_x, DOOR.y, d * 0.5 + 0.05), Vector3(DOOR.x + 0.5, 0.18, WALL + 0.14), BEAM)
	var leaf := Vector3(door_x - DOOR.x * 0.5 - 0.22, DOOR.y * 0.5, d * 0.5 + 0.72)
	m.box(leaf, Vector3(0.08, DOOR.y - 0.1, DOOR.x - 0.1), PLANK, Vector3(0.0, -20.0, 0.0))


static func _window(m: BlockoutMesh, at: Vector3, width: float) -> void:
	m.box(at, Vector3(width, 0.8, 0.1), SHADE)
	for y: float in [-0.45, 0.45]:
		m.box(at + Vector3(0.0, y, 0.03), Vector3(width + 0.3, 0.12, 0.16), BEAM)
	for x: float in [-0.5, 0.0, 0.5]:
		m.box(at + Vector3(x * width, 0.0, 0.03), Vector3(0.09, 0.8, 0.14), BEAM)


## Hollow gable roof: two thick slopes on rafters, with closed gables in `gable_color`.
static func _roof(
	m: BlockoutMesh, w: float, d: float, base_y: float, rise: float, c: Color, gable_color: Color
) -> void:
	m.gable(Vector3(0.0, base_y, 0.0), Vector3(w, rise, d + WALL), gable_color)
	var run := d * 0.5 + EAVES
	var slope := atan2(rise, d * 0.5 + WALL * 0.5)
	var length := run / cos(slope)
	var drop := rise * 0.5 - (run - d * 0.5 - WALL * 0.5) * tan(slope) * 0.5
	for side: float in [-1.0, 1.0]:
		var turn := Vector3(rad_to_deg(slope) * side, 0.0, 0.0)
		var at := Vector3(0.0, base_y + drop + 0.2, side * run * 0.5)
		m.box(at, Vector3(w + 1.3, 0.34, length + 0.2), c, turn)
		for i in 5:
			var x := (float(i) / 4.0 - 0.5) * (w + 0.8)
			m.box(at + Vector3(x, -0.22, 0.0), Vector3(0.16, 0.16, length + 0.55), BEAM, turn)
	m.box(Vector3(0.0, base_y + rise + 0.3, 0.0), Vector3(w + 1.4, 0.3, 0.7), c.darkened(0.12))


static func _chimney(m: BlockoutMesh, at: Vector3, height: float) -> void:
	m.box(at + Vector3(0.0, height * 0.5, 0.0), Vector3(0.8, height, 0.8), STONE)
	m.box(at + Vector3(0.0, height, 0.0), Vector3(1.05, 0.22, 1.05), DARK_STONE)


## The farmhouse of the concept: plaster on a stone foot, corner posts, bench and pots.
static func _house(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 0.8
	var d := s.z - 0.8
	var h := maxf(s.y * 0.52, MIN_WALL)
	_walls(m, w, d, h, -0.9, PLASTER)
	for side: float in [-1.0, 1.0]:
		var foot := Vector3(side * (w * 0.5 + 0.05), 0.35, 0.0)
		m.box(foot, Vector3(WALL + 0.12, 1.1, d + 0.6), STONE)
		for z: float in [-1.0, 1.0]:
			var post := Vector3(side * (w * 0.5 + 0.06), h * 0.5, z * (d * 0.5 + 0.06))
			m.box(post, Vector3(0.36, h, 0.36), BEAM)
	m.box(Vector3(0.0, 0.35, -d * 0.5), Vector3(w, 1.1, WALL + 0.12), STONE)
	_window(m, Vector3(1.5, h * 0.6, d * 0.5 + WALL * 0.5), 0.9)
	m.box(Vector3(1.6, 0.25, d * 0.5 + 0.55), Vector3(2.2, 0.5, 0.6), STONE)
	m.box(Vector3(1.6, 0.54, d * 0.5 + 0.55), Vector3(2.4, 0.08, 0.7), PLANK)
	_roof(m, w, d, h, s.y - h, TURF, PLASTER.darkened(0.08))
	_chimney(m, Vector3(w * 0.28, h + 0.6, -d * 0.2), s.y - h + 0.3)


## Second variant: all field stone, with a lean-to on one side.
static func _long_house(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 0.8
	var d := s.z - 0.8
	var h := maxf(s.y * 0.5, MIN_WALL)
	_walls(m, w, d, h, 1.0, STONE)
	_window(m, Vector3(-1.5, h * 0.6, d * 0.5 + WALL * 0.5), 0.8)
	_roof(m, w, d, h, s.y - h, TURF.lerp(THATCH, 0.45), PLANK)
	_chimney(m, Vector3(-w * 0.32, h + 0.5, 0.4), s.y - h + 0.5)
	var lean := Vector3(-w * 0.5 - 1.1, h * 0.78, 0.0)
	m.box(lean, Vector3(2.4, 0.2, d * 0.9), PLANK, Vector3(0.0, 0.0, 14.0))
	for z: float in [-1.0, 1.0]:
		var post := Vector3(-w * 0.5 - 2.0, h * 0.3, z * d * 0.38)
		m.box(post, Vector3(0.18, h * 0.85, 0.18), BEAM)


## Hall of the Household Heads: two stone storeys, outer stair, wide door (design 9.4).
static func _hall(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 1.4
	var d := s.z - 1.6
	var h := s.y * 0.62
	_walls(m, w, d, h, 0.0, STONE)
	m.box(Vector3(0.0, h * 0.5, d * 0.5 + 0.12), Vector3(w + 0.5, 0.3, 0.5), BEAM)
	for i in 5:
		var x := (float(i) - 2.0) * w / 5.0
		_window(m, Vector3(x, h * 0.75, d * 0.5 + WALL * 0.5), 1.0)
		if i != 2:
			_window(m, Vector3(x, h * 0.28, d * 0.5 + WALL * 0.5), 0.8)
	for side: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var corner := Vector3(side * w * 0.5, h * 0.5 - 0.4, z * d * 0.5)
			m.box(corner, Vector3(1.1, h + 0.8, 1.1), DARK_STONE)
		m.box(Vector3(side * 1.6, 1.4, d * 0.5 + 1.6), Vector3(0.3, 2.8, 0.3), BEAM)
	m.box(
		Vector3(0.0, 2.95, d * 0.5 + 1.0), Vector3(4.2, 0.22, 2.4), PLANK, Vector3(12.0, 0.0, 0.0)
	)
	for i in 9:
		var step := Vector3(w * 0.5 + 1.0, (i + 0.5) * h * 0.05, d * 0.4 - i * 0.55)
		m.box(step, Vector3(1.4, (i + 1) * h * 0.1, 0.55), DARK_STONE)
	_roof(m, w, d, h, s.y - h, TURF, STONE)
	for side: float in [-1.0, 1.0]:
		_chimney(m, Vector3(side * w * 0.36, h + 0.8, -d * 0.18), s.y - h + 0.4)


static func _granary(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 0.8
	var d := s.z - 0.8
	var h := s.y * 0.55
	_walls(m, w, d, h, 0.0, PALE_WOOD)
	m.box(Vector3(0.0, 0.1, -d * 0.5), Vector3(w + 0.7, 1.4, WALL + 0.3), STONE)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(side * w * 0.5, 0.1, 0.0), Vector3(WALL + 0.3, 1.4, d + 0.7), STONE)
	for i in 6:
		var x := (float(i) / 5.0 - 0.5) * w
		m.box(Vector3(x, h * 0.5, -d * 0.5 - 0.22), Vector3(0.22, h, 0.14), BEAM)
	m.box(Vector3(0.0, h + 0.9, d * 0.5 + 0.25), Vector3(1.4, 1.3, 0.12), SHADE)
	_roof(m, w, d, h, s.y - h, THATCH, PALE_WOOD.darkened(0.1))


## The ruined granary over the old woman's cellar: broken walls and half a roof frame.
static func _ruin(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 0.6
	var d := s.z - 0.6
	var heights := [0.95, 0.6, 0.3, 0.75, 0.5]
	for i in 5:
		var x := (float(i) - 2.0) * w / 5.0
		var h: float = s.y * 0.55 * heights[i]
		m.box(Vector3(x, h * 0.5 - 0.3, -d * 0.5), Vector3(w / 5.0, h + 0.6, WALL), STONE)
		if i == 0 or i == 3:
			var low := h * 0.6
			m.box(Vector3(x, low * 0.5 - 0.3, d * 0.5), Vector3(w / 5.0, low + 0.6, WALL), STONE)
	for i in 3:
		var h: float = s.y * 0.5 * heights[i]
		var z := (float(i) - 1.0) * d / 3.0
		m.box(Vector3(-w * 0.5, h * 0.5 - 0.3, z), Vector3(WALL, h + 0.6, d / 3.0), STONE)
	for i in 3:
		var x := -w * 0.4 + i * w * 0.22
		var lean := Vector3(35.0 + i * 9.0, 0.0, 6.0)
		m.box(Vector3(x, s.y * 0.38, -d * 0.12), Vector3(0.22, 0.22, d * 0.95), BEAM, lean)
	m.box(Vector3(w * 0.2, 0.3, 0.3), Vector3(0.24, 0.24, d * 0.8), BEAM, Vector3(8.0, 40.0, 0.0))


static func _hay_shed(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 1.2
	var d := s.z - 1.4
	var h := s.y * 0.6
	for i in 4:
		for side: float in [-1.0, 1.0]:
			var x := (float(i) / 3.0 - 0.5) * w
			m.box(Vector3(x, h * 0.5 - 0.3, side * d * 0.5), Vector3(0.3, h + 0.6, 0.3), BEAM)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(0.0, h, side * d * 0.5), Vector3(w + 0.6, 0.26, 0.3), BEAM)
	m.box(Vector3(-w * 0.2, h * 0.32, -d * 0.12), Vector3(w * 0.5, h * 0.64, d * 0.6), THATCH)
	m.box(Vector3(w * 0.2, h * 0.18, -d * 0.1), Vector3(w * 0.3, h * 0.36, d * 0.5), THATCH)
	_roof(m, w, d, h, s.y - h, THATCH.darkened(0.12), PLANK)


static func _windmill(m: BlockoutMesh, s: Vector3) -> void:
	var r := s.x * 0.5
	var body := s.y * 0.62
	m.cylinder(Vector3(0.0, -FOOTING, 0.0), r, r * 0.68, body + FOOTING, STONE)
	m.cylinder(Vector3(0.0, body, 0.0), r * 0.85, 0.0, s.y * 0.2, THATCH)
	m.box(Vector3(0.0, 1.05, r * 0.95), Vector3(1.3, 2.1, 0.5), SHADE)
	m.box(Vector3(-0.95, 1.05, r * 0.95 + 0.6), Vector3(0.1, 2.0, 1.2), PLANK)
	var hub := Vector3(0.0, body, r * 0.95)
	m.box(hub - Vector3(0.0, 0.0, r * 0.4), Vector3(0.35, 0.35, r * 0.9), BEAM)
	for i in 4:
		var turn := 22.0 + 90.0 * i
		var out := Vector3(-sin(deg_to_rad(turn)), cos(deg_to_rad(turn)), 0.0)
		var span := s.y * 0.38
		m.box(hub + out * span * 0.5, Vector3(0.2, span, 0.16), BEAM, Vector3(0.0, 0.0, turn))
		var cross := Vector3(out.y, -out.x, 0.0)
		var sail := hub + out * span * 0.6 + cross * 0.6
		m.box(sail, Vector3(1.1, span * 0.72, 0.06), BONE.darkened(0.12), Vector3(0.0, 0.0, turn))


static func _forge(m: BlockoutMesh, s: Vector3) -> void:
	var w := s.x - 1.0
	var d := s.z - 1.0
	var h := s.y * 0.58
	m.box(Vector3(0.0, h * 0.5 - 0.3, -d * 0.5), Vector3(w, h + 0.6, WALL), DARK_STONE)
	m.box(Vector3(-w * 0.5, h * 0.5 - 0.3, 0.0), Vector3(WALL, h + 0.6, d), DARK_STONE)
	for x: float in [0.0, 0.5]:
		m.box(Vector3(x * w, h * 0.5, d * 0.5), Vector3(0.3, h, 0.3), BEAM)
	m.box(Vector3(-w * 0.25, 0.5, -d * 0.25), Vector3(1.8, 1.0, 1.4), STONE)
	m.box(Vector3(-w * 0.25, 1.03, -d * 0.25), Vector3(1.2, 0.1, 0.9), CLAY)
	m.cylinder(Vector3(w * 0.15, 0.0, 0.3), 0.32, 0.28, 0.6, BEAM)
	m.box(Vector3(w * 0.15, 0.75, 0.3), Vector3(0.75, 0.28, 0.3), SHADE)
	_roof(m, w, d, h, s.y - h, TURF.darkened(0.15), PLANK)
	_chimney(m, Vector3(-w * 0.25, h, -d * 0.3), s.y - h + 0.9)


static func _watchtower(m: BlockoutMesh, s: Vector3) -> void:
	var deck := s.y * 0.68
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var leg := Vector3(x * s.x * 0.42, deck * 0.5 - 0.3, z * s.z * 0.42)
			m.box(leg, Vector3(0.28, deck + 0.7, 0.28), BEAM, Vector3(-z * 3.0, 0.0, x * 3.0))
			var post := Vector3(x * s.x * 0.45, deck + 1.1, z * s.z * 0.45)
			m.box(post, Vector3(0.18, 2.2, 0.18), BEAM)
	for y: float in [0.33, 0.66]:
		for side: float in [-1.0, 1.0]:
			var tilt := 24.0 * side
			m.box(
				Vector3(0.0, deck * y, side * s.z * 0.43),
				Vector3(s.x, 0.16, 0.14),
				PLANK,
				Vector3(0.0, 0.0, tilt)
			)
			m.box(
				Vector3(side * s.x * 0.43, deck * y, 0.0),
				Vector3(0.14, 0.16, s.z),
				PLANK,
				Vector3(tilt, 0.0, 0.0)
			)
	m.box(Vector3(0.0, deck, 0.0), Vector3(s.x + 0.5, 0.2, s.z + 0.5), PLANK)
	for side: float in [-1.0, 1.0]:
		var rail := Vector3(0.0, deck + 0.95, side * s.z * 0.47)
		m.box(rail, Vector3(s.x + 0.2, 0.14, 0.1), PALE_WOOD)
		m.box(
			Vector3(side * s.x * 0.47, deck + 0.95, 0.0), Vector3(0.1, 0.14, s.z + 0.2), PALE_WOOD
		)
	m.gable(Vector3(0.0, deck + 2.2, 0.0), Vector3(s.x + 0.9, s.y - deck - 2.2, s.z + 0.9), THATCH)
	for side: float in [-0.25, 0.25]:
		var ladder := Vector3(side, deck * 0.5, s.z * 0.5 + 0.35)
		m.box(ladder, Vector3(0.08, deck, 0.08), PALE_WOOD)
	for i in 14:
		var rung := Vector3(0.0, (i + 0.5) * deck / 14.0, s.z * 0.5 + 0.35)
		m.box(rung, Vector3(0.5, 0.06, 0.06), PALE_WOOD)


## The tower-house of the north-west hill: thick walls, one corner fallen in.
static func _tower(m: BlockoutMesh, s: Vector3) -> void:
	var r := s.x * 0.5 - 0.7
	var columns := 6
	var wide := (r * 2.0 + 1.4) / columns
	for side in 4:
		var turn := 90.0 * side
		var basis := Basis(Vector3.UP, deg_to_rad(turn))
		for i in columns:
			var from_corner := (
				absf(float(i) - (columns - 1)) if side == 0 else float(i) if side == 1 else 9.0
			)
			var h := s.y * clampf(0.28 + 0.16 * from_corner, 0.0, 1.0)
			h -= float((i * 7 + side * 3) % 4) * 0.45
			var x := (float(i) + 0.5) * wide - r - 0.7
			if side == 2 and i == 2:
				# The doorway of the ground floor.
				m.box(
					basis * Vector3(x, 3.0 + (h - 3.0) * 0.5, r),
					Vector3(wide, h - 3.0, 1.4),
					STONE,
					Vector3(0.0, turn, 0.0)
				)
				continue
			var color := STONE if (i + side) % 2 == 0 else STONE.darkened(0.06)
			m.box(
				basis * Vector3(x, h * 0.5 - 0.6, r),
				Vector3(wide, h + 1.2, 1.4),
				color,
				Vector3(0.0, turn, 0.0)
			)
			if h > 9.0 and i % 2 == 1:
				var slit := basis * Vector3(x, h * 0.55, r + 0.68)
				m.box(slit, Vector3(0.35, 1.6, 0.1), SHADE, Vector3(0.0, turn, 0.0))
	for level: float in [0.3, 0.55]:
		for i in 3:
			var z := -r * 0.5 + i * r * 0.4
			m.box(Vector3(-r * 0.3, s.y * level, z), Vector3(r * 1.3, 0.35, 0.35), BEAM)


static func _ruin_wall(m: BlockoutMesh, s: Vector3) -> void:
	var steps := [0.55, 0.9, 1.0, 0.7, 0.35]
	for i in steps.size():
		var h: float = s.y * steps[i]
		var x := (float(i) - 2.0) * s.x / 5.0
		m.box(Vector3(x, h * 0.5 - 0.4, 0.0), Vector3(s.x / 5.0, h + 0.8, s.z), STONE)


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


static func _fence(m: BlockoutMesh, s: Vector3) -> void:
	_rails(m, Basis.IDENTITY, Vector3.ZERO, s.x, s.y, 0.0)


## Ploughed ridges along X, one every 1.2 m.
static func _furrows(m: BlockoutMesh, s: Vector3) -> void:
	var rows := int(s.z / 1.2)
	for i in rows:
		var z := (float(i) + 0.5) * s.z / rows - s.z * 0.5
		var color := EARTH if i % 2 == 0 else EARTH.lightened(0.05)
		m.gable(Vector3(0.0, -0.08, z), Vector3(s.x, s.y + 0.08, 0.95), color)


static func _scarecrow(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, s.y * 0.45, 0.0), Vector3(0.1, s.y * 0.95, 0.1), BEAM)
	m.box(Vector3(0.0, s.y * 0.68, 0.0), Vector3(1.5, 0.08, 0.08), BEAM, Vector3(0.0, 0.0, 6.0))
	m.box(Vector3(0.0, s.y * 0.58, 0.0), Vector3(0.6, 0.75, 0.28), CLOTH)
	m.cylinder(Vector3(0.0, s.y * 0.78, 0.0), 0.17, 0.14, 0.32, THATCH)
	m.cylinder(Vector3(0.0, s.y * 0.9, 0.0), 0.36, 0.0, 0.24, CLAY.darkened(0.2))


static func _haystack(m: BlockoutMesh, s: Vector3) -> void:
	var r := s.x * 0.5
	m.cylinder(Vector3(0.0, -0.2, 0.0), r * 0.9, r, s.y * 0.45 + 0.2, THATCH)
	m.cylinder(Vector3(0.0, s.y * 0.45, 0.0), r * 1.02, 0.1, s.y * 0.55, THATCH.lightened(0.08))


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


static func _signpost(m: BlockoutMesh, s: Vector3) -> void:
	var lean := Vector3(4.0, 0.0, -7.0)
	m.box(Vector3(0.0, s.y * 0.5 - 0.2, 0.0), Vector3(0.18, s.y + 0.4, 0.18), BEAM, lean)
	var top := s.y * 0.88
	m.box(Vector3(0.35, top, 0.1), Vector3(1.2, 0.3, 0.07), PLANK, Vector3(0.0, 12.0, 4.0))
	m.box(
		Vector3(-0.2, top - 0.42, 0.1), Vector3(1.1, 0.28, 0.07), PLANK, Vector3(0.0, -24.0, -5.0)
	)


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


static func _trough(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.18, 0.0), Vector3(s.x, 0.2, s.z), PLANK)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(0.0, s.y * 0.6, side * s.z * 0.5), Vector3(s.x, s.y * 0.7, 0.08), PLANK)
		m.box(Vector3(side * s.x * 0.5, s.y * 0.5, 0.0), Vector3(0.1, s.y, s.z + 0.1), BEAM)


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


## A squared stone, narrower at the top: boundary stones and standing stones.
static func _stone(m: BlockoutMesh, s: Vector3) -> void:
	var lean := Vector3(4.0, 0.0, 5.0)
	m.box(Vector3(0.0, s.y * 0.3 - 0.2, 0.0), Vector3(s.x, s.y * 0.7 + 0.4, s.z), STONE, lean)
	m.box(Vector3(-0.02, s.y * 0.8, 0.0), Vector3(s.x * 0.8, s.y * 0.4, s.z * 0.85), STONE, lean)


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


static func _hatch(m: BlockoutMesh, s: Vector3) -> void:
	m.box(Vector3(0.0, 0.05, 0.0), Vector3(s.x + 0.4, 0.4, s.z + 0.4), STONE)
	m.box(Vector3(0.0, 0.26, 0.0), Vector3(s.x, 0.04, s.z), SHADE)
	m.box(Vector3(-s.x * 0.5, 0.75, 0.0), Vector3(0.08, 1.1, s.z), PLANK, Vector3(0.0, 0.0, 18.0))


static func _bridge(m: BlockoutMesh, s: Vector3) -> void:
	var planks := int(s.x / 0.4)
	for i in planks:
		var x := (float(i) + 0.5) * s.x / planks - s.x * 0.5
		m.box(Vector3(x, 0.0, 0.0), Vector3(0.36, 0.12, s.z), PLANK if i % 3 else PALE_WOOD)
	for side: float in [-1.0, 1.0]:
		m.box(Vector3(0.0, -0.18, side * s.z * 0.4), Vector3(s.x + 0.6, 0.26, 0.26), BEAM)
