## Measures how the people of a village move in their level: feet that slide, bodies that start,
## stop or turn in one frame, walks frozen in mid step, poses that jump, hands far from the work.
## The same numbers as creature_motion_audit, for VillageLife.
##
## godot --headless --fixed-fps 60 --path . res://tools/godot/villager_motion_audit.tscn --
##   <land> [seconds=90] [out.json]
extends Node

## A foot is on the ground below this height over its lowest (m).
const CONTACT := 0.018
const SLIDES := 0.2
## A person does not gain or lose speed faster than this (m/s2), nor spin (rad/s2).
const HARD := 12.0
const HARD_TURN := 60.0
## Farthest the hips of who stands are from the middle of the feet: beyond it one would fall (m).
const BALANCE := 0.3
## A bone that changes speed by more than this in a frame (m per frame).
const JUMP := 0.05
const FEET: Array[String] = ["DEF-toe.L", "DEF-toe.R"]
const LINE := (
	"%-16s cammina %3.0f%%  scivola %4.1f%% (%.2f m)  bruschi %d (max %.0f m/s2)  "
	+ "scatti di giro %d  passo congelato %d  salti %d  sbilanciato %d (%.2f m %s)  mani %.2f m"
)
const SKIP := ["DEF-f_", "thumb", "MCH", "ORG"]

var _life: VillageLife
var _rows: Dictionary[String, Dictionary] = {}
var _last: Dictionary[String, Dictionary] = {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var seconds := float(args[1]) if args.size() > 1 else 90.0
	seed(7)
	var world := (
		load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate() as StillmereWorld
	)
	world.with_player = false
	add_child(world)
	world.terrain.collision_mode = 3
	await _frames(3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_life = world.find_children("*", "VillageLife", true, false)[0]
	_life._settings["active_distance"] = 1e6
	_life._settings["visible_to"] = 1e6
	var clock := world.find_children("*", "DayNightCycle", true, false)
	if not clock.is_empty():
		clock[0].time_of_day = 9.0
	var camera := Camera3D.new()
	add_child(camera)
	camera.global_position = _life.routines[0].villager.global_position + Vector3.UP * 3.0
	camera.make_current()
	await _frames(30)
	for routine in _life.routines:
		var who: String = routine.person["id"]
		_rows[who] = {
			"frames": 0,
			"walking": 0,
			"slide": 0,
			"slid_m": 0.0,
			"hard": 0,
			"turns": 0,
			"frozen": 0,
			"jumps": 0,
			"falls": 0,
			"worst_change": 0.0,
			"hands": 0.0,
			"clips": {}
		}
		_last[who] = {}
		for layer in routine.villager.skeleton.find_children("*", "CreatureFooting", false, false):
			(layer as CreatureFooting).reach_of_view = 1e6
		routine.villager.skeleton.skeleton_updated.connect(_measure.bind(routine))
	await _frames(roundi(seconds * 60.0))
	_report(land, args[2] if args.size() > 2 else "")
	get_tree().quit()


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _measure(routine: VillagerRoutine) -> void:
	var who: String = routine.person["id"]
	var row := _rows[who]
	var last := _last[who]
	var villager := routine.villager
	var frame := Engine.get_process_frames()
	if last.get("frame", -1) == frame:
		# The modifiers update the skeleton again: only the last pose of a frame is seen.
		last["now"] = _pose(villager)
		return
	if last.has("now"):
		_compare(routine, row, last)
	last["frame"] = frame
	last["now"] = _pose(villager)


static func _pose(villager: Villager) -> Dictionary:
	var skeleton := villager.skeleton
	var bones := PackedVector3Array()
	for bone in skeleton.get_bone_count():
		bones.append(skeleton.global_transform * skeleton.get_bone_global_pose(bone).origin)
	return {"bones": bones, "at": villager.global_position, "yaw": villager.global_rotation.y}


## `last["now"]` is the finished pose of the frame before, `last["old"]` the one before it.
func _compare(routine: VillagerRoutine, row: Dictionary, last: Dictionary) -> void:
	var now: Dictionary = last["now"]
	var skeleton := routine.villager.skeleton
	var fps := 60.0
	row["frames"] += 1
	row["clips"][String(routine.villager.animator.current_animation)] = true
	var walking := routine.phase == VillagerRoutine.Phase.WALK
	row["walking"] += int(walking)
	if last.has("old"):
		var old: Dictionary = last["old"]
		var velocity: Vector3 = (now["at"] - old["at"]) * fps
		velocity.y = 0.0
		var spin := angle_difference(old["yaw"], now["yaw"]) * fps
		if last.has("velocity"):
			var change: float = (velocity - last["velocity"]).length() * fps
			row["worst_change"] = maxf(row["worst_change"], change)
			row["hard"] += int(change > HARD)
			row["turns"] += int(absf(spin - last["spin"]) * fps > HARD_TURN)
		last["velocity"] = velocity
		last["spin"] = spin
		if (
			String(routine.villager.animator.current_animation).contains("Walk")
			and velocity.length() < 0.05
		):
			row["frozen"] += 1
		var slid := false
		var contact := CONTACT * skeleton.motion_scale
		for name in FEET:
			var bone := skeleton.find_bone(name)
			var a: Vector3 = old["bones"][bone]
			var b: Vector3 = now["bones"][bone]
			var low: float = last.get(name, INF)
			low = minf(low + 0.0004, b.y)
			last[name] = low
			if b.y < low + contact and a.y < low + contact:
				var step := Vector2(b.x - a.x, b.z - a.z).length()
				if step * fps > SLIDES:
					slid = true
					row["slid_m"] += step
		row["slide"] += int(slid)
		if last.has("older"):
			_jump(routine, row, last["older"], old, now)
		last["older"] = old
	last["old"] = now
	if routine.phase == VillagerRoutine.Phase.STAY and routine.has_method("carried"):
		_hands(routine, row)
		if not routine._seated:
			_balance(routine, row, now["bones"])


func _jump(
	routine: VillagerRoutine, row: Dictionary, a: Dictionary, b: Dictionary, c: Dictionary
) -> void:
	var worst := 0.0
	var where := ""
	for bone in routine.villager.skeleton.get_bone_count():
		var name := routine.villager.skeleton.get_bone_name(bone)
		if SKIP.any(func(part: String) -> bool: return name.contains(part)):
			continue
		var bend: float = (c["bones"][bone] - 2.0 * b["bones"][bone] + a["bones"][bone]).length()
		if bend > worst:
			worst = bend
			where = name
	if worst > JUMP:
		row["jumps"] += 1
		var key := "%s %s" % [routine.villager.animator.current_animation, where]
		(row.get_or_add("where", {}) as Dictionary)[key] = snappedf(worst, 0.001)


## Counts the frames in which the body hangs out of its feet.
func _balance(routine: VillagerRoutine, row: Dictionary, bones: PackedVector3Array) -> void:
	var skeleton := routine.villager.skeleton
	var feet := Vector3.ZERO
	for name in FEET:
		feet += bones[skeleton.find_bone(name)] * 0.25
		feet += bones[skeleton.find_bone(name.replace("toe", "foot"))] * 0.25
	var out := bones[skeleton.find_bone("DEF-hips")] - feet
	var far := Vector2(out.x, out.z).length()
	row["falls"] += int(far > BALANCE)
	if far > float(row.get("off", 0.0)):
		row["off"] = far
		row["off_clip"] = String(routine.villager.animator.current_animation)


## Distance of the hands from the point of work at the moment they touch it.
func _hands(routine: VillagerRoutine, row: Dictionary) -> void:
	var work: Variant = routine._work_point()
	var villager := routine.villager
	var clip := StringName(villager.animator.current_animation)
	if work == null or Villager.work_of(clip).is_empty() or clip != routine._clip():
		return
	var length := villager.animator.current_animation_length
	var at := float(Villager.work_of(clip).get("at", 0.5)) * length
	if absf(villager.animator.current_animation_position - at) > 0.02:
		return
	var spot := Vector3.ZERO
	var sides := Villager.work_sides(clip)
	for side in sides:
		var hand := villager.skeleton.find_bone("DEF-hand." + side)
		var pose := villager.skeleton.get_bone_global_pose(hand).orthonormalized()
		var tip := (
			Villager.grip_basis() * Vector3.UP * float(Villager.work_of(clip).get("tip", 0.0))
		)
		spot += (
			villager.skeleton.global_transform * (pose * (Vector3.UP * VillagerHands.FIST + tip))
		)
	var gap := (spot / sides.length()).distance_to(routine.global_transform * (work as Vector3))
	row["hands"] = maxf(row["hands"], gap)


func _report(land: String, path: String) -> void:
	var total := {
		"frames": 0,
		"walking": 0,
		"slide": 0,
		"hard": 0,
		"turns": 0,
		"frozen": 0,
		"jumps": 0,
		"falls": 0
	}
	print("== ", land)
	for who in _rows:
		var row := _rows[who]
		for key: String in total:
			total[key] += row[key]
		print(
			(
				LINE
				% [
					who,
					100.0 * row["walking"] / row["frames"],
					100.0 * row["slide"] / row["frames"],
					row["slid_m"],
					row["hard"],
					row["worst_change"],
					row["turns"],
					row["frozen"],
					row["jumps"],
					row["falls"],
					row.get("off", 0.0),
					row.get("off_clip", ""),
					row["hands"]
				]
			)
		)
		if row.has("where"):
			print("    ", row["where"])
	print(
		"TOTALE ", land, " ", total, " scivola %.2f%%" % (100.0 * total["slide"] / total["frames"])
	)
	if path != "":
		FileAccess.open(path, FileAccess.WRITE).store_string(
			JSON.stringify({"total": total, "people": _rows}, "\t")
		)
