## What hangs in the harbour hangs from something, and the smoke of the tower finds its way out.
extends GdUnitTestSuite

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
## The panes of a lantern that is always lit.
const LIT_PANE := "corno_acceso"
## How far from its flame the panes of a lantern can be (m).
const LANTERN := 0.3
## The longest arm a lantern stands on, with the unevenness of the rock (m).
const ARM := 0.6
const ROCK: Array[String] = ["Grotta", "Pilastri", "Nicchia", "rupe_nord_4"]
const TURNS := 16

var _level: NarrowsZone


func before() -> void:
	_level = auto_free(LEVEL.instantiate())
	_level.with_player = false
	add_child(_level)


func test_every_cellar_light_sits_in_a_lantern() -> void:
	var panes := PackedVector3Array()
	for path: NodePath in [^"Cantina", ^"Scaletta"]:
		var pieces := _level.get_node(path).find_children("*", "MeshInstance3D", true, false)
		for drawn: MeshInstance3D in pieces:
			for i in drawn.mesh.get_surface_count():
				if drawn.mesh.surface_get_material(i).resource_name == LIT_PANE:
					var spots: PackedVector3Array = drawn.mesh.surface_get_arrays(i)[0]
					panes.append_array(drawn.global_transform * spots)
	assert_array(panes).is_not_empty()
	for lamp: Array in _level.data["lumi"]:
		var at := NarrowsPorto.point_of(lamp)
		var near := Array(panes).any(
			func(spot: Vector3) -> bool: return spot.distance_to(at) < LANTERN
		)
		assert_bool(near).override_failure_message("no lantern at %s" % at).is_true()


func test_every_cellar_lantern_is_on_a_wall() -> void:
	var rocks: Array[TriangleMesh] = []
	for title in ROCK:
		var drawn: MeshInstance3D = _level.find_child(title, true, false)
		assert_object(drawn).is_not_null()
		rocks.append(drawn.mesh.generate_triangle_mesh())
	for lamp: Array in _level.data["lumi"]:
		var at := NarrowsPorto.point_of(lamp)
		var found := false
		for i in TURNS:
			var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / TURNS)
			for rock in rocks:
				found = found or not rock.intersect_segment(at, at + way * ARM).is_empty()
		assert_bool(found).override_failure_message("%s hangs in the air" % at).is_true()


func test_the_smoke_of_the_tower_fits_the_hole_and_comes_out_above_it() -> void:
	var tower: LightTower = _level.get_node(^"Torre")
	var inside: SixWaySmoke = tower.get_node(^"SmokeInside")
	var outside: SixWaySmoke = tower.get_node(^"SmokeOutside")
	assert_float(inside.position.y).is_greater(tower.fire_at.y)
	assert_float(inside.position.y + inside.speed.x * inside.life).is_greater(tower.vent_at.y)
	assert_float(outside.position.y).is_greater(tower.vent_at.y)
	assert_float(inside.size * inside.growth * 0.5).is_less(tower.hood_radius)
	assert_float(outside.ring).is_equal_approx(tower.hood_radius, 0.01)
