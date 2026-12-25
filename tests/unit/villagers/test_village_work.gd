## The work of the people of the villages: things taken, carried and put down, hands on the real
## place, roads, hours of the day and lines in passing.
extends GdUnitTestSuite

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const PEOPLE := "res://src/levels/%s/data/%s_people.json"
const CRATE := "res://assets/art/3d/props/village_goods/crate_fish/crate_fish.glb"
const STEP := 1.0 / 30.0
const LONGEST_LINE := 60


func _flat_ground(_x: float, _z: float) -> float:
	return 0.0


func _add(person: Dictionary, items: Array = [], ways: VillageWays = null) -> VillagerRoutine:
	var data := {"id": "somebody", "figure": "smith"}
	data.merge(person)
	var village := auto_free(Node3D.new()) as Node3D
	add_child(village)
	var routine := VillagerRoutine.create(data, _flat_ground)
	routine.ways = ways
	for entry: Dictionary in items:
		var place := VillageLife._item_place(entry, _flat_ground)
		routine.items[entry["id"]] = VillageItem.create(entry, place, 100.0)
		village.add_child(routine.items[entry["id"]])
	village.add_child(routine)
	return routine


## Lets time go by until `done`, for a minute at most.
func _until(routine: VillagerRoutine, done: Callable) -> bool:
	for i in 1800:
		routine.advance(STEP, null)
		routine.villager.animator.advance(STEP)
		if done.call():
			return true
	return false


func test_a_crate_goes_from_the_ground_to_its_new_place() -> void:
	var crate := {"id": "crate", "model": CRATE, "at": [0, 0, 0.42]}
	var steps := [
		{"take": "crate", "at": [0, 0]},
		{"leave": [3, 0, 0.42, 90], "at": [3, 0]},
		{"clip": "", "at": [0, -2], "face": [0, 1], "seconds": 5},
	]
	var routine := _add({"steps": steps, "home": [0, -4]}, [crate])
	var item := routine.items["crate"]
	assert_bool(_until(routine, func() -> bool: return routine.carried() == item)).is_true()
	assert_str(String(routine._idle())).is_equal("Carry_Idle")
	assert_bool(_until(routine, func() -> bool: return routine.step == 2)).is_true()
	assert_object(routine.carried()).is_null()
	assert_vector(item.position).is_equal_approx(Vector3(3, 0, 0.42), Vector3.ONE * 0.01)
	# It does not fly back to the hands from afar: that step and the next are passed over.
	assert_bool(_until(routine, func() -> bool: return routine.step != 2)).is_false()
	assert_object(routine.carried()).is_null()
	# A new part of the day out of sight begins with free hands and everything in its place.
	item.back_to_start()
	assert_bool(_until(routine, func() -> bool: return routine.carried() == item)).is_true()
	routine.go_home(false)
	assert_object(item.carrier).is_null()
	assert_vector(item.position).is_equal_approx(Vector3(0, 0, 0.42), Vector3.ONE * 0.01)


func test_what_is_taken_away_comes_back_only_when_nobody_looks() -> void:
	var entry := {"id": "crate", "model": CRATE, "at": [1, 0, 1], "renew": 2.0}
	var village := auto_free(Node3D.new()) as Node3D
	add_child(village)
	var item := VillageItem.create(entry, Transform3D.IDENTITY, 100.0)
	village.add_child(item)
	item.put_away()
	assert_bool(item.is_free()).is_false()
	item.wait(3.0, func(_at: Vector3) -> bool: return true)
	assert_bool(item.visible).is_false()
	item.wait(0.1, func(_at: Vector3) -> bool: return false)
	assert_bool(item.is_free()).is_true()


func test_a_long_tool_is_taken_from_its_wall_and_put_back() -> void:
	var broom := {"id": "broom", "tool": "broom", "at": [0, 1.05, 0.42], "lean": 10}
	var steps := [
		{"take": "broom", "at": [0, 0]},
		{"clip": "Sweep", "at": [2, 0], "face": [2, 1], "seconds": 1},
		{"leave": "back", "at": [0, 0]},
		{"clip": "", "at": [0, -2], "face": [0, 1], "seconds": 5},
	]
	var routine := _add({"steps": steps}, [broom])
	var item := routine.items["broom"]
	var sweeping := func() -> bool: return routine.villager.animator.current_animation == "Sweep"
	assert_bool(_until(routine, sweeping)).is_true()
	assert_object(routine.carried()).is_same(item)
	# It is the very broom that was at the wall, and no other appears in the hand.
	assert_int(routine.villager.find_children("WorkTool*", "", true, false).size()).is_equal(0)
	assert_bool(_until(routine, func() -> bool: return routine.step == 3)).is_true()
	assert_vector(item.position).is_equal_approx(Vector3(0, 1.05, 0.42), Vector3.ONE * 0.01)


func test_the_hands_are_brought_to_the_place_of_the_work() -> void:
	var steps := [{"clip": "Knead", "at": [0, 0], "touch": [0.0, 0.80, 0.45], "seconds": 60}]
	var routine := _add({"steps": steps})
	var villager := routine.villager
	var at := float(Villager.work_of(&"Knead")["at"])
	villager.animator.seek(at * villager.animator.current_animation_length, true)
	villager.animator.pause()
	await await_idle_frame()
	# What the modifiers do is only seen while the skeleton is being updated.
	var middle: Array[Vector3] = [Vector3.ZERO]
	var look := func() -> void:
		middle[0] = Vector3.ZERO
		for side: String in ["L", "R"]:
			var hand := villager.skeleton.find_bone("DEF-hand." + side)
			var pose := villager.skeleton.get_bone_global_pose(hand).orthonormalized()
			var fist := pose * Vector3(0, VillagerHands.FIST, 0)
			middle[0] += villager.skeleton.global_transform * fist * 0.5
	villager.skeleton.skeleton_updated.connect(look)
	for i in 40:
		villager.skeleton.advance(0.05)
		await await_idle_frame()
	assert_float(middle[0].distance_to(Vector3(0.0, 0.80, 0.45))).is_less(0.04)


func test_they_gather_speed_and_brake() -> void:
	var steps := [
		{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 0.1},
		{"clip": "", "at": [0, 6], "face": [0, 7], "seconds": 5},
	]
	var routine := _add({"steps": steps})
	var before := routine.villager.position
	var pace := 0.0
	var fastest := 0.0
	for i in 300:
		routine.advance(STEP, null)
		var now := routine.villager.position.distance_to(before) / STEP
		before = routine.villager.position
		assert_float(absf(now - pace)).is_less(0.16)
		pace = now
		fastest = maxf(fastest, now)
	assert_float(fastest).is_greater(routine.villager.walk_speed() * 0.95)
	assert_float(before.z).is_equal_approx(6.0, VillagerRoutine.REACHED + 0.02)


func test_the_road_goes_through_the_shortest_ways() -> void:
	var points := {"a": [0, 0], "b": [5, 0], "c": [5, 5], "far": [-30, 0]}
	var ways := VillageWays.create(points, [["a", "b"], ["b", "c"], ["a", "far"], ["far", "c"]])
	assert_array(ways.between("a", "c")).is_equal([Vector2(0, 0), Vector2(5, 0), Vector2(5, 5)])


func test_a_new_part_of_the_day_begins_when_the_step_is_over() -> void:
	var day := [
		{"from": 6, "steps": [{"clip": "", "at": [0, 0], "face": [0, 1], "seconds": 1}]},
		{"from": 12, "steps": [{"clip": "", "at": [2, 0], "face": [2, 1], "seconds": 1}]},
	]
	var routine := _add({"day": day})
	routine.follow_hour(12.5)
	assert_float(routine.villager.position.x).is_equal_approx(0.0, 0.01)
	var there := func() -> bool: return absf(routine.villager.position.x - 2.0) < 0.15
	assert_bool(_until(routine, there)).is_true()


func test_every_thing_taken_is_put_down_and_every_place_exists() -> void:
	for land in LANDS:
		var data := VillageLife.read(PEOPLE % [land, land])
		var items := {}
		for entry: Dictionary in data.get("items", []):
			assert_bool(items.has(entry["id"])).is_false()
			items[entry["id"]] = entry
			var path: String = entry.get("model", "")
			if entry.has("tool"):
				path = Villager.TOOLS % [entry["tool"], entry["tool"]]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()
		for person: Dictionary in data["people"]:
			var who := "%s %s" % [land, person["id"]]
			var parts: Array = person.get("day", [person])
			for part: Dictionary in parts:
				var in_hand := false
				for step: Dictionary in part["steps"]:
					if step.has("take"):
						assert_bool(items.has(step["take"])).override_failure_message(who).is_true()
						assert_bool(in_hand).override_failure_message(who).is_false()
						in_hand = true
					elif step.has("leave"):
						assert_bool(in_hand).override_failure_message(who).is_true()
						in_hand = false
					if data.has("ways") and step.has("by"):
						assert_bool(data["ways"].has(step["by"])).is_true()
				assert_bool(in_hand).override_failure_message(who).is_false()


func test_what_they_say_is_short_and_translated() -> void:
	var italian := FileAccess.get_file_as_string(
		ProjectSettings.globalize_path("res://locale/it.po")
	)
	for land in LANDS:
		for person: Dictionary in VillageLife.read(PEOPLE % [land, land])["people"]:
			var said: Array = person.get("lines", []).duplicate()
			for step: Dictionary in VillagerRoutine.all_steps(person):
				said.append_array(step.get("lines", []))
			assert_array(said).override_failure_message(land + " " + person["id"]).is_not_empty()
			for line: String in said:
				assert_int(line.length()).override_failure_message(line).is_less_equal(LONGEST_LINE)
				var key := 'msgid "%s"' % line.c_escape()
				assert_bool(italian.contains(key)).override_failure_message(line).is_true()


func test_who_sat_is_on_their_feet_when_the_hour_changes_unseen() -> void:
	var routine := _add(
		{
			"day":
			[
				{
					"from": 0.0,
					"steps":
					[
						{
							"at": [0, 0],
							"face": [0, 1],
							"sit": 0.5,
							"clip": "Sitting_Idle",
							"time": 900.0
						}
					]
				},
				{"from": 12.0, "steps": [{"at": [3, 0], "clip": "Idle", "time": 900.0}]},
			]
		}
	)
	routine.follow_hour(6.0, true)
	assert_bool(routine._seated).is_true()
	routine.follow_hour(13.0, true)
	assert_bool(routine._seated).is_false()
	assert_float(routine.villager.feet.drop).is_equal(0.0)
	assert_float(routine.villager.animator.speed_scale).is_equal(1.0)


func test_who_is_called_home_walks_with_free_hands() -> void:
	var routine := _add(
		{
			"home": [0, 6],
			"steps":
			[
				{
					"at": [0, 0],
					"face": [0, 1],
					"touch": [0.2, 0.9, 0.5],
					"clip": "Hammer",
					"time": 900.0
				}
			]
		}
	)
	(
		assert_bool(
			_until(
				routine, func() -> bool: return routine.villager.hands._wanted["R"] != Vector3.ZERO
			)
		)
		. is_true()
	)
	routine.go_home(true)
	(
		assert_bool(
			_until(routine, func() -> bool: return routine.phase == VillagerRoutine.Phase.WALK)
		)
		. is_true()
	)
	assert_vector(routine.villager.hands._wanted["R"]).is_equal(Vector3.ZERO)
	# Wren goes away: nobody is left standing in the dark.
	routine.go_home(false)
	assert_bool(routine.at_home).is_true()


func test_a_load_goes_up_with_the_hands_and_rests_on_the_shoulder() -> void:
	var sack := {"id": "sack", "model": CRATE, "at": [0, 0, 0.42], "yaw": 90, "hold": "shoulder"}
	var routine := _add(
		{
			"steps":
			[
				{"at": [0, 0], "face": [0, 1], "take": "sack"},
				{"at": [0, 0], "clip": "Idle", "time": 900.0}
			]
		},
		[sack]
	)
	var item := routine.items["sack"]
	assert_bool(_until(routine, func() -> bool: return item.carrier != null)).is_true()
	assert_float(routine.villager.hands.heave).is_less(0.5)
	assert_bool(_until(routine, func() -> bool: return routine.step == 1)).is_true()
	assert_float(routine.villager.hands.heave).is_equal(1.0)


func test_a_load_does_not_spin_when_it_is_put_down() -> void:
	var item := auto_free(VillageItem.new()) as VillageItem
	item.data = {"hold": "shoulder"}
	for yaw: float in [70.0, 250.0]:
		var place := Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), Vector3.ZERO)
		assert_float(item.across(place, Vector3.RIGHT).basis.z.dot(Vector3.RIGHT)).is_greater(0.9)


func test_a_new_gesture_starts_from_where_the_body_is() -> void:
	var villager := auto_free(Villager.create(&"smith")) as Villager
	add_child(villager)
	var skeleton := villager.skeleton
	var hand := skeleton.find_bone("DEF-upper_arm.R")
	villager.blend._process_modification_with_delta(STEP)
	villager.blend._process_modification_with_delta(STEP)
	var before := skeleton.get_bone_pose_rotation(hand)
	villager.play(&"Hammer")
	var jump := before.angle_to(skeleton.get_bone_pose_rotation(hand))
	villager.blend._process_modification_with_delta(STEP)
	var shown := before.angle_to(skeleton.get_bone_pose_rotation(hand))
	assert_float(jump).is_greater(0.2)
	assert_float(shown).is_less(jump * 0.25)
