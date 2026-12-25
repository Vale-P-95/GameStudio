## The people of the villages: their files are right, they keep off the paths and the places the
## player needs, and their day goes round without jumps.
extends GdUnitTestSuite

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const PEOPLE := "res://src/levels/%s/data/%s_people.json"
const LAYOUT := "res://src/levels/%s/data/%s_layout.json"
## Nobody stops closer than this to the middle of a path (m).
const PATH_CLEAR := 1.5
## Circles wider than this are whole squares, not places to keep free.
const WIDE_POI := 20.0
const STEP := 1.0 / 30.0


func _flat_ground(_x: float, _z: float) -> float:
	return 2.0


func _add(person: Dictionary) -> VillagerRoutine:
	var routine := VillagerRoutine.create(person, _flat_ground)
	add_child(routine)
	auto_free(routine)
	return routine


func _person(steps: Array, more := {}) -> Dictionary:
	var person := {"id": "somebody", "figure": "smith", "steps": steps}
	person.merge(more)
	return person


func test_files_name_figures_and_clips_that_exist() -> void:
	var library := auto_free(Villager.create(&"pim")) as Villager
	add_child(library)
	for land in LANDS:
		var data := VillageLife.read(PEOPLE % [land, land])
		assert_dict(data).is_not_empty()
		var ids := {}
		for person: Dictionary in data["people"]:
			assert_bool(ids.has(person["id"])).is_false()
			ids[person["id"]] = true
			assert_array(Array(Villager.figures())).contains([person["figure"]])
			for step: Dictionary in VillagerRoutine.all_steps(person):
				var clip: String = step.get("clip", "")
				var known := clip == "" or library.animator.has_animation(clip)
				assert_bool(known).override_failure_message(clip).is_true()


func test_every_villager_of_a_village_has_a_face_of_their_own() -> void:
	for land in LANDS:
		var figures := {}
		for person: Dictionary in VillageLife.read(PEOPLE % [land, land])["people"]:
			assert_bool(figures.has(person["figure"])).is_false()
			figures[person["figure"]] = true


func test_nobody_stops_on_a_path_or_where_one_rests() -> void:
	for land in LANDS:
		var layout := VillageLife.read(LAYOUT % [land, land])
		for person: Dictionary in VillageLife.read(PEOPLE % [land, land])["people"]:
			for step: Dictionary in VillagerRoutine.all_steps(person):
				if not step.has("at"):
					continue
				var at := Vector2(step["at"][0], step["at"][1])
				var who := "%s %s at %s" % [land, person["id"], at]
				var gap := _distance_to_paths(at, layout["paths"])
				assert_float(gap).override_failure_message(who).is_greater(PATH_CLEAR)
				for poi: Dictionary in layout["pois"]:
					var reach := float(poi["r"])
					if not poi["kind"] in ["rest", "arena"] or reach > WIDE_POI:
						continue
					var away := at.distance_to(Vector2(poi["x"], poi["z"]))
					assert_float(away).override_failure_message(who).is_greater(reach)


func test_the_box_of_a_thing_is_as_high_as_what_one_sees() -> void:
	for land in LANDS:
		var data := VillageLife.read(PEOPLE % [land, land])
		for prop: Dictionary in data.get("props", []):
			var thing := (
				auto_free(VillageLife._prop(prop, _flat_ground, data["settings"])) as Node3D
			)
			var seen := AABB()
			for mesh: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
				seen = seen.merge(mesh.transform * mesh.get_aabb())
			var box := (thing.get_node("Body").get_child(0) as CollisionShape3D).shape as BoxShape3D
			var gap := absf(seen.end.y - box.size.y)
			assert_float(gap).override_failure_message(land).is_less(0.1)


func test_feet_follow_a_slope_without_steps() -> void:
	# Like the terrain: one height for each whole metre, along x and z.
	var steps := func(x: float, z: float) -> float: return floorf(x) * 0.5 + floorf(z) * 0.2
	for at: Vector2 in [Vector2(3.25, 1.75), Vector2(3.75, 1.25), Vector2(-2.5, -0.1)]:
		var height := VillagerRoutine.ground_height(steps, at)
		assert_float(height).is_equal_approx(at.x * 0.5 + at.y * 0.2, 0.0001)


func _distance_to_paths(at: Vector2, paths: Dictionary) -> float:
	var nearest := INF
	for key: String in paths:
		var points: Array = paths[key]["pts"]
		for i in range(1, points.size()):
			var from := Vector2(points[i - 1][0], points[i - 1][1])
			var to := Vector2(points[i][0], points[i][1])
			nearest = minf(
				nearest, at.distance_to(Geometry2D.get_closest_point_to_segment(at, from, to))
			)
	return nearest


func test_walks_to_the_next_place_at_the_pace_of_the_feet() -> void:
	var steps := [
		{"clip": "Hammer", "at": [0, 0], "face": [0, 1], "seconds": 1},
		{"clip": "", "at": [3, 0], "face": [3, 1], "seconds": 1},
	]
	var routine := _add(_person(steps))
	var speed := routine.villager.walk_speed()
	var before := routine.villager.position
	var arrived := false
	for i in 400:
		routine.advance(STEP, null)
		var moved := routine.villager.position.distance_to(before)
		assert_float(moved).is_less_equal(speed * STEP * 1.01)
		before = routine.villager.position
		arrived = arrived or (routine.step == 1 and routine.phase == VillagerRoutine.Phase.STAY)
	assert_bool(arrived).is_true()
	assert_float(before.y).is_equal_approx(2.0, 0.001)


func test_people_far_away_move_a_few_times_a_second() -> void:
	var life: VillageLife = auto_free(VillageLife.new())
	life._settings = {"active_distance": 45.0, "visible_to": 100.0}
	add_child(life)
	life.set_process(false)
	var camera := Camera3D.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	life.add_child(camera)
	camera.position.z = 60.0
	camera.current = true
	var routine := _add(_person([{"clip": "Hammer", "at": [0, 0], "face": [0, 1], "seconds": 9}]))
	life.routines = [routine]
	life.update_near(routine.villager.global_position + Vector3.RIGHT * 60.0)
	assert_bool(routine.visible).is_true()
	assert_bool(routine.villager.animator.active).is_false()
	var from := routine.villager.animator.current_animation_position
	for i in 10:
		life._move_the_far(STEP, null)
	var moved := routine.villager.animator.current_animation_position - from
	# A third of a second, less or more one beat: each starts at its own moment.
	assert_float(moved).is_between(0.2, 0.45)
	# Behind the camera nobody pays for them.
	camera.rotation.y = PI
	from = routine.villager.animator.current_animation_position
	for i in 10:
		life._move_the_far(STEP, null)
	assert_float(routine.villager.animator.current_animation_position).is_equal(from)
	var gone := 101.0 + VillageLife.GONE_BY
	life.update_near(routine.villager.global_position + Vector3.RIGHT * gone)
	assert_bool(routine.visible).is_false()
	assert_int(life._far.size()).is_equal(0)


func test_sits_down_and_stands_up_without_jumps() -> void:
	var steps := [
		{"clip": "", "at": [0, 2], "face": [0, 3], "seconds": 0.5},
		{"clip": "Sitting_Idle", "at": [0, 0], "face": [0, 1], "seconds": 1, "sit": 0.45},
	]
	var routine := _add(_person(steps))
	var before := routine.villager.position
	var highest := 0.0
	for i in 900:
		routine.advance(STEP, null)
		var here := routine.villager.position
		assert_float(here.distance_to(before)).is_less(0.05)
		highest = maxf(highest, here.y)
		before = here
	assert_float(highest).is_equal_approx(2.45 - routine.villager.seat_height(), 0.001)


func test_thighs_slope_until_the_feet_reach_the_floor() -> void:
	var thigh := Vector3(0.0, -0.02, 0.4)
	var turned := SeatedLegs.slope(thigh, 0.12) * thigh
	assert_float(turned.y).is_equal_approx(-0.14, 0.001)
	assert_float(turned.length()).is_equal_approx(thigh.length(), 0.001)
	assert_float(turned.z).is_greater(0.0)


func test_waits_when_wren_stands_in_front() -> void:
	var steps := [
		{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 0.1},
		{"clip": "", "at": [0, 8], "face": [0, 9], "seconds": 1},
	]
	var routine := _add(_person(steps))
	var wren := auto_free(Node3D.new()) as Node3D
	add_child(wren)
	wren.position = Vector3(0.0, 2.0, 3.0)
	for i in 400:
		routine.advance(STEP, wren)
	assert_float(routine.villager.position.z).is_less(2.6)
	wren.position.x = 6.0
	for i in 120:
		routine.advance(STEP, wren)
	assert_float(routine.villager.position.z).is_greater(3.5)


func test_goes_home_at_night_and_comes_back() -> void:
	var steps := [{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 5}]
	var routine := _add(_person(steps, {"home": [2, 0]}))
	routine.go_home(true)
	for i in 200:
		routine.advance(STEP, null)
	assert_bool(routine.at_home).is_true()
	assert_bool(routine.visible).is_false()
	routine.come_out()
	for i in 300:
		routine.advance(STEP, null)
	assert_bool(routine.visible).is_true()
	assert_float(routine.villager.position.length()).is_equal_approx(2.0, 0.3)


func test_nobody_appears_or_vanishes_at_the_door_at_once() -> void:
	var steps := [{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 5}]
	var routine := _add(_person(steps, {"home": [2, 0]}))
	routine.go_home(true)
	var was := 1.0
	while not routine.at_home:
		routine.advance(STEP, null)
		var size := _shown(routine)
		assert_float(was - size).is_between(-0.001, 0.12)
		was = size
	assert_float(was).is_less(0.05)
	routine.come_out()
	assert_float(_shown(routine)).is_less(0.05)
	for i in ceili(VillagerRoutine.DOOR_TIME / STEP) + 1:
		routine.advance(STEP, null)
		var size := _shown(routine)
		assert_float(size - was).is_between(-0.001, 0.12)
		was = size
	assert_float(was).is_equal_approx(1.0, 0.001)


## How much of a villager is seen: 1 whole, 0 nothing.
func _shown(routine: VillagerRoutine) -> float:
	var parts := routine.villager.find_children("*", "GeometryInstance3D", true, false)
	return 1.0 - (parts[0] as GeometryInstance3D).transparency


func test_whoever_starts_the_day_in_sight_comes_out_of_the_door() -> void:
	var life: VillageLife = auto_free(VillageLife.new())
	life._settings = {"active_distance": 45.0, "visible_to": 100.0, "hours": [6, 21]}
	add_child(life)
	life.set_process(false)
	var camera := Camera3D.new()
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	life.add_child(camera)
	camera.current = true
	camera.position.z = 70.0
	var steps := [{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 5}]
	var routine := _add(_person(steps, {"home": [2, 0]}))
	routine.go_home(false)
	assert_bool(life._is_near(routine.villager.global_position)).is_false()
	assert_bool(life._is_seen_coming_out(routine)).is_true()
	camera.rotation.y = PI
	assert_bool(life._is_seen_coming_out(routine)).is_false()


func test_night_finds_them_on_the_way_and_they_still_go_by_their_own_road() -> void:
	var steps := [
		{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 1},
		{"clip": "", "at": [3, 0], "face": [0, 1], "seconds": 5, "home_via": [[3, 2]]},
	]
	var routine := _add(_person(steps, {"home": [0, 2]}))
	while routine.phase != VillagerRoutine.Phase.WALK:
		routine.advance(STEP, null)
	routine.go_home(true)
	var farthest := 0.0
	for i in 400:
		routine.advance(STEP, null)
		farthest = maxf(farthest, minf(routine.villager.position.x, routine.villager.position.z))
	assert_bool(routine.at_home).is_true()
	# Straight home they would cut the corner and never be far along both axes.
	assert_float(farthest).is_greater(1.6)


func test_night_is_outside_the_hours() -> void:
	assert_bool(VillageLife.is_night(5.9, [6, 21])).is_true()
	assert_bool(VillageLife.is_night(6.0, [6, 21])).is_false()
	assert_bool(VillageLife.is_night(21.0, [6, 21])).is_true()


func test_a_worker_keeps_the_tool_in_hand_between_two_jobs() -> void:
	var smith := auto_free(Villager.create(&"smith")) as Villager
	add_child(smith)
	var hammer := smith.model.find_child("Tool", true, false) as Node3D
	for clip: StringName in [&"Hammer", &"Idle", &"Walk"]:
		smith.play(clip)
		assert_bool(hammer.visible).is_true()


func test_a_figure_in_other_clothes_wears_the_shape_of_its_model() -> void:
	var cartwright := auto_free(Villager.create(&"cartwright")) as Villager
	add_child(cartwright)
	assert_str(cartwright.model.scene_file_path).ends_with("woodcutter.glb")
