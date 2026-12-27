## Measures how the feet of a creature meet the ground in the game: how deep the drawn soles sink,
## how high they float while they stand, how far the standing foot slides, how straight the legs
## get and how suddenly the knees move. "Galleggia" is how high the worst standing sole in ten is.
##
## The real Creature walks, runs, brakes and turns by a fixed script, with its brain off, so two
## runs can be compared. The soles are the vertices of the mesh, not the bones.
##
## godot --headless --fixed-fps 60 --path . -s res://tools/godot/creature_weight_bench.gd --
##   hodag,humbaba [piedi=no] [pendenza=12] [dettagli]
extends SceneTree

const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
const LEGS: Array[Array] = [
	["hind_upper", "hind_lower", "hind_foot", "hind_toe"],
	["front_upper", "front_lower", "front_foot", "front_toe"],
	["thigh", "shin", "foot", "toe"],
]
## Seconds and what the body does then: share of walk or run, and way of turning.
const SCRIPT: Array[Array] = [
	[0.0, "fermo", 0.0, 0.0, 0.0],
	[1.0, "cammina", 1.0, 0.0, 0.0],
	[4.0, "cammina e gira", 1.0, 0.0, 1.0],
	[6.0, "corre", 0.0, 1.0, 0.0],
	[9.0, "corre e gira", 0.0, 1.0, -0.6],
	[11.0, "frena", 0.0, 0.0, 0.0],
	[12.0, "gira sul posto", 0.0, 0.0, 1.0],
	[13.5, "fine", 0.0, 0.0, 0.0],
]
## A sole under this height (m, for a leg of 1 m) stands.
const STANDS := 0.02


class Foot:
	var name := ""
	var upper := -1
	var lower := -1
	var foot := -1
	var toe := -1
	var length := 1.0
	## Drawn points under the foot: [bones, weights, places in each bone].
	var points: Array[Array] = []
	var last := Vector3.INF
	## The bone CreatureFooting holds, and where it was while held.
	var sole := -1
	var last_sole := Vector3.INF
	var last_bend := INF
	var last_turn := 0.0


# Untyped on purpose: with -s this script compiles before the autoloads.
var _creature: CharacterBody3D
var _skeleton: Skeleton3D
var _feet: Array[Foot] = []
var _names: PackedStringArray
var _options := {}
var _time := -0.5
var _frame := 0
var _table := {}
var _phase := ""


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_names = args[0].split(",") if not args.is_empty() else PackedStringArray(["hodag"])
	for arg in args.slice(1):
		_options[arg.get_slice("=", 0)] = arg.get_slice("=", 1)
	var ground := StaticBody3D.new()
	ground.collision_layer = 1
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	ground.rotation.x = deg_to_rad(float(_options.get("pendenza", "0")))
	root.add_child(ground)


func _physics_process(delta: float) -> bool:
	_frame += 1
	if _frame < 5:
		return false
	if _creature == null:
		if _names.is_empty():
			return true
		_spawn()
		return false
	_time += delta
	var now: Array = SCRIPT[0]
	for row in SCRIPT:
		if _time >= float(row[0]):
			now = row
	_phase = now[1] if _time >= 0.0 else ""
	if _phase == "fine":
		_report()
		_creature.free()
		_creature = null
		_names.remove_at(0)
		return _names.is_empty()
	_drive(now, delta)
	return false


func _spawn() -> void:
	_time = -0.5
	_table = {}
	_feet = []
	var id := _names[0]
	_creature = (load(SCENE % [id, id]) as PackedScene).instantiate()
	root.add_child(_creature)
	if _creature.get("bt_player") != null:
		_creature.bt_player.set_active(false)
	_skeleton = _creature.find_children("*", "Skeleton3D", true, false)[0]
	_find_feet()
	if _options.get("piedi", "") == "no":
		var layer := _skeleton.get_node_or_null("Footing")
		if layer != null:
			layer.active = false
	_skeleton.skeleton_updated.connect(_measure)


func _drive(row: Array, delta: float) -> void:
	var speed: float = _creature.data.walk_speed * row[2] + _creature.data.run_speed * row[3]
	var way: Vector3 = _creature.facing().rotated(Vector3.UP, 0.9 * float(row[4]))
	var ahead: Vector3 = _creature.global_position + way * 30.0
	if speed > 0.0:
		_creature.move_toward_point(ahead, speed, delta)
		return
	_creature.stop()
	if row[4] != 0.0:
		_creature.face(ahead, delta)


func _find_feet() -> void:
	for leg in LEGS:
		for side: String in [".L", ".R"]:
			var foot := Foot.new()
			foot.name = leg[2] + side
			foot.upper = _skeleton.find_bone(leg[0] + side)
			foot.lower = _skeleton.find_bone(leg[1] + side)
			foot.foot = _skeleton.find_bone(leg[2] + side)
			if foot.upper < 0 or foot.lower < 0 or foot.foot < 0:
				continue
			var a := _skeleton.get_bone_global_rest(foot.upper).origin
			var b := _skeleton.get_bone_global_rest(foot.lower).origin
			var c := _skeleton.get_bone_global_rest(foot.foot).origin
			foot.length = a.distance_to(b) + b.distance_to(c)
			foot.toe = _skeleton.find_bone(leg[3] + side)
			foot.sole = foot.toe if foot.toe >= 0 else foot.foot
			_feet.append(foot)
	_find_points()


## The outermost vertices of every foot, looking down from many sides. Reading a whole mesh takes
## long, so they are kept in user:// until the model changes.
func _find_points() -> void:
	var model := _creature.get_node("Visual/Model") as Node3D
	var kept := (
		"user://soles3_%s_%d.var" % [_names[0], FileAccess.get_modified_time(model.scene_file_path)]
	)
	if FileAccess.file_exists(kept):
		var all: Array = FileAccess.open(kept, FileAccess.READ).get_var()
		for i in _feet.size():
			_feet[i].points.assign(all[i])
		return
	var ways: Array[Vector3] = []
	for ring in 5:
		for step in 12:
			var flat := Vector2.from_angle(TAU * step / 12.0) * sin(ring * 0.3)
			ways.append(Vector3(flat.x, -cos(ring * 0.3), flat.y))
	var owner_of := {}
	for i in _feet.size():
		owner_of[_feet[i].foot] = i
		owner_of[_feet[i].toe] = i
	owner_of.erase(-1)
	var best := {}
	for node in _creature.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.skin == null or mesh.mesh == null:
			continue
		var bones := PackedInt32Array()
		var feet := PackedInt32Array()
		for i in mesh.skin.get_bind_count():
			var bone := _skeleton.find_bone(mesh.skin.get_bind_name(i))
			bones.append(bone if bone >= 0 else mesh.skin.get_bind_bone(i))
			feet.append(owner_of.get(bones[i], -1))
		for surface in mesh.mesh.get_surface_count():
			var arrays := mesh.mesh.surface_get_arrays(surface)
			var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var owners: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
			var each := owners.size() / maxi(places.size(), 1)
			for v in places.size():
				# The first bone of a vertex is the one that moves it most.
				var foot := feet[owners[v * each]]
				if foot < 0 or not _is_near(_feet[foot], places[v]):
					continue
				for w in ways.size():
					var key := foot * 100 + w
					var far := ways[w].dot(places[v])
					if best.has(key) and far <= best[key][0]:
						continue
					var point := [PackedInt32Array(), PackedFloat32Array(), PackedVector3Array()]
					for k in each:
						if weights[v * each + k] > 0.0:
							var bind := owners[v * each + k]
							point[0].append(bones[bind])
							point[1].append(weights[v * each + k])
							point[2].append(mesh.skin.get_bind_pose(bind) * places[v])
					best[key] = [far, point]
	for key: int in best:
		var points := _feet[key / 100].points
		if best[key][1] not in points:
			points.append(best[key][1])
	FileAccess.open(kept, FileAccess.WRITE).store_var(
		_feet.map(func(foot: Foot) -> Array: return foot.points)
	)


func _place(point: Array) -> Vector3:
	var out := Vector3.ZERO
	for i in point[0].size():
		out += _skeleton.get_bone_global_pose(point[0][i]) * (point[2][i] as Vector3) * point[1][i]
	return _skeleton.global_transform * out


func _measure() -> void:
	if _phase == "" or _phase == "fine":
		return
	var delta := 1.0 / Engine.physics_ticks_per_second
	var row: Dictionary = _table.get_or_add(
		_phase,
		{
			"lowest": [],
			"slide": [],
			"straight": 0.0,
			"snap": 0.0,
			"frames": 0,
			"over": [],
			"held": []
		}
	)
	row.frames += 1
	var up := Vector3.UP.rotated(Vector3.RIGHT, deg_to_rad(float(_options.get("pendenza", "0"))))
	var size := _skeleton.global_basis.get_scale().y
	for foot in _feet:
		var low := INF
		var where := Vector3.ZERO
		for point in foot.points:
			var at := _place(point)
			if at.dot(up) < low:
				low = at.dot(up)
				where = at
		var ankle := _skeleton.global_transform * _skeleton.get_bone_global_pose(foot.foot).origin
		if _options.has("dettagli"):
			_trace(foot, low)
		var sole := _skeleton.global_transform * _skeleton.get_bone_global_pose(foot.sole).origin
		if _is_held(foot):
			row.over.append(low)
			if foot.last_sole != Vector3.INF:
				var moved := sole - foot.last_sole
				row.held.append(Vector2(moved.x, moved.z).length() / delta)
			foot.last_sole = sole
		else:
			foot.last_sole = Vector3.INF
		if low < STANDS * foot.length * size:
			row.lowest.append(low)
			if foot.last != Vector3.INF:
				row.slide.append(
					Vector2(ankle.x - foot.last.x, ankle.z - foot.last.z).length() / delta
				)
			foot.last = ankle
		else:
			foot.last = Vector3.INF
		var a := _skeleton.get_bone_global_pose(foot.upper).origin
		var b := _skeleton.get_bone_global_pose(foot.lower).origin
		var c := _skeleton.get_bone_global_pose(foot.foot).origin
		var bend := (b - a).angle_to(c - b)
		row.straight = maxf(row.straight, a.distance_to(c) / foot.length)
		var turn := bend - foot.last_bend if foot.last_bend != INF else 0.0
		row.snap = maxf(row.snap, absf(rad_to_deg(turn - foot.last_turn)))
		foot.last_bend = bend
		foot.last_turn = turn


## True while CreatureFooting says that the foot stands.
func _is_held(foot: Foot) -> bool:
	var layer: Object = _skeleton.get_node_or_null("Footing")
	if layer == null:
		return false
	return layer.legs.any(func(leg: Object) -> bool: return leg.foot == foot.foot and leg.mode == 1)


## Skin of the belly and of the armpit is tied to some feet too, but it is no sole.
func _is_near(foot: Foot, at: Vector3) -> bool:
	var ankle := _skeleton.get_bone_global_rest(foot.foot).origin
	var far := Vector2(at.x - ankle.x, at.z - ankle.z).length()
	if foot.toe >= 0:
		var toe := _skeleton.get_bone_global_rest(foot.toe).origin
		far = minf(far, Vector2(at.x - toe.x, at.z - toe.z).length())
	return far < ankle.y * 1.8


## One line for every foot and frame, to find when something goes wrong.
func _trace(foot: Foot, low: float) -> void:
	var player: AnimationPlayer = (
		_creature.visual.find_children("*", "AnimationPlayer", true, false)[0]
	)
	var layer: Object = _skeleton.get_node_or_null("Footing")
	var how := ""
	if layer != null:
		for leg: Object in layer.legs:
			if leg.foot == foot.foot:
				how = "modo %d spinta %.2f alza %.2f" % [leg.mode, leg.offset.length(), leg.lift]
	print(
		(
			"T %.2f %s %s@%.2f passo %.2f  suola %.1f cm  %s"
			% [
				_time,
				foot.name,
				player.current_animation,
				player.current_animation_position,
				_creature.velocity.length(),
				low * 100.0,
				how,
			]
		)
	)


func _report() -> void:
	var count := 0
	for foot in _feet:
		count += foot.points.size()
	print("== %s: %d piedi, %d punti di suola" % [_names[0], _feet.size(), count])
	print(
		(
			"fase             affonda max/medio cm  galleggia cm  scivola med./90%  tesa  scatto  "
			+ "scivola tenuto 90%"
		)
	)
	for phase: String in _table:
		var row: Dictionary = _table[phase]
		var low: Array = row.lowest
		var slide: Array = row.slide
		var over: Array = row.over
		var held: Array = row.held
		held.sort()
		over.sort()
		low.sort()
		slide.sort()
		if low.is_empty() or slide.is_empty():
			print("%-16s mai a terra" % phase)
			continue
		print(
			(
				"%-16s %6.1f %6.1f        %6.1f          %6.2f %6.2f            %5.1f%%    %5.1f    %5.2f"
				% [
					phase,
					-100.0 * float(low[0]),
					-100.0 * float(low[low.size() / 2]),
					100.0 * float(over[over.size() * 9 / 10]) if not over.is_empty() else 0.0,
					slide[slide.size() / 2],
					slide[slide.size() * 9 / 10],
					100.0 * row.straight,
					row.snap,
					held[held.size() * 9 / 10] if not held.is_empty() else 0.0,
				]
			)
		)
