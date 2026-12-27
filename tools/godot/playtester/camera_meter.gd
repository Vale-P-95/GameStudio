## Watches the camera on every drawn frame while something else plays: does the view jump, shake,
## come too close, end inside a thing or under the water, lose Wren, hide the way ahead or the foe?
## It measures what is on screen, not how the camera works, so two versions can be compared.
## Add it to the tree, tell it what is being played with `begin`, and read `totals` and the book.
extends Node

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")

## Points of the body that are looked for: side and height (m).
const BODY: Array[Vector2] = [
	Vector2(0.0, 1.6), Vector2(0.0, 1.2), Vector2(0.0, 0.7), Vector2(0.24, 1.3), Vector2(-0.24, 1.3)
]
## Middle of the view of the body, from which distances are taken (m over the feet).
const PIVOT := 1.4
## Jump of the size of Wren on screen in one frame that no eye takes for a movement (share), by
## severity: medium, serious, critical.
const POPS: Array[float] = [0.045, 0.12, 0.35]
## Under this change of distance in one frame nothing jumps, however near the camera is (m).
const POP_FLOOR := 0.04
## Changes of direction of the distance in SHAKE_FRAMES that make a shake, each at least this (m).
const SHAKE_TURNS := 5
const SHAKE_FRAMES := 30
const SHAKE_STEP := 0.015
## Change in one frame of the step of the point the camera hangs from: a stair felt as a blow (m).
const JOLT := 0.05
## Nearer than this the body fills the view, and under the second number the camera is in it (m).
const NEAR := 1.0
const IN_BODY := 0.55
## Half size of the near plane: something nearer than this is cut open (m).
const LENS := 0.09
## Seconds a state lasts before it is a defect, and before it is one degree worse.
const HIDDEN_AFTER := 0.3
const HIDDEN_LONG := 1.2
const NEAR_AFTER := 0.4
const FOE_AFTER := 0.5
const WAY_AFTER := 0.8
## The way ahead is asked this far in front of her (m).
const WAY := 5.0
## The things around are gathered anew when she has moved this much (m).
const GATHER_STEP := 1.5
const GATHER := 14.0
## Longer than this in one frame she was moved by hand: not a movement of the camera (m).
const MOVED := 1.0
## A turn of the view in one frame that no hand makes: the player of the test put it there (rad).
const CUT_TURN := 0.35
## Frames left out after she was moved, or after a door.
const SETTLE := 20

## States of the view that last: name -> [kind, seconds before it counts, severity, words].
const STATES := {
	"hidden":
	[
		"Wren nascosta",
		HIDDEN_AFTER,
		FindingBook.Severity.MEDIUM,
		"Per %.1f s Wren non si vede: davanti c'è %s."
	],
	"leaves":
	[
		"Wren dietro le foglie",
		HIDDEN_LONG,
		FindingBook.Severity.MINOR,
		"Per %.1f s Wren è coperta da %s."
	],
	"inside":
	[
		"telecamera dentro un oggetto",
		0.03,
		FindingBook.Severity.SERIOUS,
		"Per %.2f s la telecamera è dentro %s."
	],
	"under":
	[
		"telecamera sotto il terreno",
		0.03,
		FindingBook.Severity.CRITICAL,
		"Per %.2f s la telecamera è sotto %s."
	],
	"water":
	[
		"telecamera sott'acqua",
		0.1,
		FindingBook.Severity.SERIOUS,
		"Per %.1f s la telecamera è sotto %s."
	],
	"near":
	[
		"telecamera addosso",
		NEAR_AFTER,
		FindingBook.Severity.MEDIUM,
		"Per %.1f s la telecamera sta a meno di un metro da Wren, spinta da %s."
	],
	"body":
	[
		"telecamera dentro Wren",
		0.1,
		FindingBook.Severity.SERIOUS,
		"Per %.1f s la telecamera è nel corpo di Wren, spinta da %s."
	],
	"lost":
	[
		"Wren fuori dall'inquadratura",
		0.1,
		FindingBook.Severity.CRITICAL,
		"Per %.1f s Wren è fuori dall'inquadratura (%s)."
	],
	"way":
	[
		"percorso nascosto",
		WAY_AFTER,
		FindingBook.Severity.MINOR,
		"Per %.1f s la strada davanti a Wren è coperta da %s."
	],
	"foe":
	[
		"nemico nascosto",
		FOE_AFTER,
		FindingBook.Severity.MEDIUM,
		"Per %.1f s il nemico agganciato è coperto da %s."
	],
	"foe_out":
	[
		"nemico fuori dall'inquadratura",
		FOE_AFTER,
		FindingBook.Severity.SERIOUS,
		"Per %.1f s il nemico agganciato è fuori dall'inquadratura (%s)."
	],
	"foe_wren":
	[
		"nemico dietro Wren",
		FOE_AFTER,
		FindingBook.Severity.MEDIUM,
		"Per %.1f s il nemico agganciato è coperto da %s."
	],
	"aim":
	[
		"mira coperta",
		FOE_AFTER,
		FindingBook.Severity.MEDIUM,
		"Per %.1f s il mirino punta contro %s, vicino alla telecamera."
	],
}

## What is being played, for the report: "sentieri", "giro sul posto", "interni"...
var phase := ""
var place := ""
## Direction she walks to, flat; zero when nothing is ahead of her.
var way := Vector3.ZERO
## Point of the locked foe, or INF.
var foe := Vector3.INF
var aiming := false
## The surface of the water over a spot, NAN where it is dry.
var water := Callable()
## The height of the ground at x and z, NAN off the land; not asked in rooms.
var ground := Callable()
## Numbers by phase: frames, seconds in each state, jumps by severity, sums of the distance.
var totals: Dictionary[String, Dictionary] = {}
## The worst jumps, with the frames around them, for the comparison film.
var worst: Array[Dictionary] = []
var extra: Dictionary = {}
## Frames seen since the start.
var played := 0

var _hero: Player
var _book: FindingBook
var _index: VisualIndex
## The things around her: solid ones, and those with leaves.
var _solids: Array[VisualIndex.Thing] = []
var _leafy: Array[VisualIndex.Thing] = []
## Of those, the ones that can matter in this frame.
var _solids_now: Array[VisualIndex.Thing] = []
var _leafy_now: Array[VisualIndex.Thing] = []
var _gathered := Vector3.INF
var _skip := SETTLE
var _last_feet := Vector3.INF
var _last_gap := NAN
var _last_yaw := 0.0
var _last_step := 0.0
## The step before the last jump: the frame after a jump is not a second one.
var _calm_step := 0.0
var _last_hold := Vector3.INF
var _last_hold_step := Vector3.INF
var _steps := PackedFloat32Array()
var _since: Dictionary[String, Dictionary] = {}
var _trace: Array[Dictionary] = []
var _leaves: Dictionary[Mesh, TriangleMesh] = {}


func _init(hero: Player, book: FindingBook, index: VisualIndex) -> void:
	_hero = hero
	_book = book
	_index = index
	# After the host of the camera (300).
	process_priority = 1000
	name = "CameraMeter"


## Tells what is played from now on; the first frames are not measured.
func begin(new_phase: String, new_place: String) -> void:
	_close_all()
	phase = new_phase
	place = new_place
	way = Vector3.ZERO
	foe = Vector3.INF
	aiming = false
	skip()


## She has been moved by hand.
func skip() -> void:
	_close_all()
	_skip = SETTLE


## Other things to see around her: a room built after the index.
func use_index(index: VisualIndex) -> void:
	_index = index
	_gathered = Vector3.INF


func finish() -> void:
	_close_all()


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or phase == "":
		return
	played += 1
	var feet := _hero.get_global_transform_interpolated().origin
	if _last_feet.is_finite() and feet.distance_to(_last_feet) > MOVED:
		skip()
	_last_feet = feet
	var turned := angle_difference(_last_yaw, _hero.camera_rig.yaw)
	_last_yaw = _hero.camera_rig.yaw
	if absf(turned) > CUT_TURN:
		skip()
	if _skip > 0:
		_skip -= 1
		_last_gap = NAN
		_last_step = 0.0
		_calm_step = 0.0
		_last_hold = Vector3.INF
		_last_hold_step = Vector3.INF
		_steps.clear()
		_trace.clear()
		return
	if feet.distance_to(_gathered) > GATHER_STEP:
		_gather(feet)
	var eye := camera.global_position
	_pick(feet, eye)
	var sums: Dictionary = totals.get_or_add(phase, {"frames": 0, "gap": 0.0, "pops": [0, 0, 0]})
	sums["frames"] += 1
	var gap := eye.distance_to(feet + Vector3.UP * PIVOT)
	sums["gap"] += gap
	_watch_movement(gap, eye, camera, delta)
	_watch_hold(feet, eye, camera, delta)
	_watch_body(feet, eye, camera, gap, delta)
	_watch_place(eye, camera, delta)
	_watch_goal(feet, eye, camera, delta)


# --- Movement ---


func _watch_movement(gap: float, eye: Vector3, camera: Camera3D, delta: float) -> void:
	var step := 0.0 if is_nan(_last_gap) else gap - _last_gap
	(
		_trace
		. append(
			{
				"gap": snappedf(gap, 0.001),
				"eye": _numbers(eye),
				"yaw": snappedf(camera.global_rotation.y, 0.001),
				"pitch": snappedf(camera.global_rotation.x, 0.001),
			}
		)
	)
	if _trace.size() > 60:
		_trace.pop_front()
	if not is_nan(_last_gap):
		# A steady run of the distance is a movement; only its sudden change is a jump.
		var jerk := minf(absf(step - _last_step), absf(step - _calm_step))
		# In a long frame a movement goes farther: that is the game being slow, not the camera.
		jerk /= maxf(delta * 60.0, 1.0)
		var share := jerk / maxf(minf(gap, _last_gap), 0.3)
		if jerk > POP_FLOOR and share > POPS[0]:
			_note_pop(share, step, gap)
		else:
			_calm_step = step
		_steps.append(step)
		if _steps.size() > SHAKE_FRAMES:
			_steps.remove_at(0)
		_watch_shake()
	_last_step = step
	_last_gap = gap


## The point the camera hangs from follows her: a step that it copies shakes the whole view.
func _watch_hold(feet: Vector3, eye: Vector3, camera: Camera3D, delta: float) -> void:
	var back := camera.global_basis.z
	var hold := eye - back * (eye - feet - Vector3.UP * 1.5).dot(back)
	if _last_hold.is_finite():
		var step := hold - _last_hold
		# Toward and away from her is the distance, which has its own measure.
		step -= back * step.dot(back)
		var jolt := 0.0
		if _last_hold_step.is_finite():
			jolt = (step - _last_hold_step).length() / maxf(delta * 60.0, 1.0)
		if jolt > JOLT:
			totals[phase]["jolts"] = int(totals[phase].get("jolts", 0)) + 1
			_add(
				"sobbalzo della telecamera",
				FindingBook.Severity.SERIOUS if jolt > JOLT * 4.0 else FindingBook.Severity.MEDIUM,
				Player.State.keys()[_hero.state],
				"La vista sobbalza di %.0f cm in un fotogramma (%s)." % [jolt * 100.0, phase],
				{"share": snappedf(jolt, 0.001)}
			)
		_last_hold_step = step
	_last_hold = hold


func _note_pop(share: float, step: float, gap: float) -> void:
	var degree := 0
	while degree < 2 and share > POPS[degree + 1]:
		degree += 1
	totals[phase]["pops"][degree] += 1
	var severity: int = [
		FindingBook.Severity.MEDIUM, FindingBook.Severity.SERIOUS, FindingBook.Severity.CRITICAL
	][degree]
	var by := _pusher()
	_add(
		"scatto della telecamera",
		severity,
		by,
		(
			"In un fotogramma la telecamera passa da %.2f a %.2f m da Wren (%s), per %s."
			% [gap - step, gap, phase, by]
		),
		{"jump": snappedf(absf(step), 0.01), "share": snappedf(share, 0.001)}
	)
	worst.append({"share": share, "from": gap - step, "to": gap, "spot": _spot()})
	if worst.size() > 40:
		worst.sort_custom(
			func(a: Dictionary, b: Dictionary) -> bool: return a["share"] > b["share"]
		)
		worst.resize(20)


## In and out, in and out: a shake, even when each step alone is small.
func _watch_shake() -> void:
	var turns := 0
	var way_now := 0.0
	for step in _steps:
		if absf(step) < SHAKE_STEP:
			continue
		if way_now != 0.0 and signf(step) != way_now:
			turns += 1
		way_now = signf(step)
	if turns < SHAKE_TURNS:
		return
	totals[phase]["shakes"] = int(totals[phase].get("shakes", 0)) + 1
	var by := _pusher()
	_add(
		"telecamera che trema",
		FindingBook.Severity.SERIOUS,
		by,
		(
			"La telecamera va avanti e indietro %d volte in mezzo secondo (%s), per %s."
			% [turns, phase, by]
		),
		{}
	)
	_steps.clear()


# --- What is on screen ---


func _watch_body(feet: Vector3, eye: Vector3, camera: Camera3D, gap: float, delta: float) -> void:
	var side := camera.global_basis.x
	var solid := 0
	var leafy := 0
	var by := ""
	var leaf := ""
	var seen := false
	for spot in BODY:
		var point := feet + Vector3.UP * minf(spot.y, _tall() - 0.1) + side * spot.x
		seen = seen or camera.is_position_in_frustum(point)
		var found := blocker(point, eye)
		if found != "":
			solid += 1
			by = found
			continue
		var over := _leaves_between(point, eye)
		if over != "":
			leafy += 1
			leaf = over
	_state("hidden", solid == BODY.size(), by, delta)
	_state("leaves", solid < BODY.size() and solid + leafy == BODY.size(), leaf, delta)
	if solid >= 3:
		totals[phase]["half_hidden"] = float(totals[phase].get("half_hidden", 0.0)) + delta
	_state("near", gap < NEAR and gap >= IN_BODY, "", delta)
	_state("body", gap < IN_BODY, "", delta)
	# Over her head, with her back to a wall, is the case of `near`.
	_state("lost", not seen and gap >= NEAR, "la vista guarda altrove", delta)


## The camera itself: in a thing, under the ground, under the water.
func _watch_place(eye: Vector3, camera: Camera3D, delta: float) -> void:
	var by := ""
	for thing in _solids_now:
		if not thing.box.grow(LENS).has_point(eye):
			continue
		if _is_cut(thing, eye, camera):
			by = "«%s»" % VisualIndex.name_of(thing)
			break
	_state("inside", by != "", by, delta)
	var height: float = ground.call(eye.x, eye.z) if ground.is_valid() else NAN
	_state(
		"under",
		not is_nan(height) and eye.y < height - 0.05 and _ground_over(eye),
		"il terreno",
		delta
	)
	var surface: float = water.call(eye) if water.is_valid() else NAN
	_state("water", not is_nan(surface) and eye.y < surface + 0.02, "la superficie", delta)


## True when the lens touches a face of the thing, or looks at the back of one: it is in it.
func _is_cut(thing: VisualIndex.Thing, eye: Vector3, camera: Camera3D) -> bool:
	var b := camera.global_basis
	for toward: Vector3 in [-b.z, b.x, -b.x, b.y, -b.y]:
		if not _index.hit(thing, eye, eye + toward * LENS).is_empty():
			return true
	var backs := 0
	for toward: Vector3 in [-b.z, b.x, -b.x, b.y, -b.y]:
		var found := _index.hit(thing, eye, eye + toward * 20.0)
		if not found.is_empty() and not found["front"]:
			backs += 1
	return backs == 5


func _ground_over(eye: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(eye + Vector3.UP * 30.0, eye, 1)
	for i in 6:
		var hit := _space().intersect_ray(ray)
		if hit.is_empty():
			return false
		if _is_ground(hit["collider"]):
			return true
		ray.exclude += [hit["rid"]]
	return false


func _watch_goal(feet: Vector3, eye: Vector3, camera: Camera3D, delta: float) -> void:
	var by := ""
	if way != Vector3.ZERO and (-camera.global_basis.z).dot(way) > 0.5:
		var ahead := feet + way * WAY
		var height: float = ground.call(ahead.x, ahead.z) if ground.is_valid() else feet.y
		ahead.y = (feet.y if is_nan(height) else maxf(height, feet.y - 2.0)) + 1.0
		# Only what the view adds: a wall between her and the way is a wall.
		if camera.is_position_in_frustum(ahead) and blocker(feet + Vector3.UP * 1.5, ahead) == "":
			by = blocker(ahead, eye)
	_state("way", by != "", by, delta)
	var over := ""
	var out := false
	var behind_her := false
	if foe.is_finite() and blocker(feet + Vector3.UP * 1.5, foe) == "":
		over = blocker(foe, eye)
		out = not camera.is_position_in_frustum(foe)
		behind_her = not out and _is_behind_her(feet, camera)
	_state("foe", over != "", over, delta)
	_state("foe_out", out, "vista stretta o distanza corta", delta)
	_state("foe_wren", over == "" and behind_her, "Wren", delta)
	var stop := ""
	if aiming:
		stop = blocker(eye - camera.global_basis.z * (eye.distance_to(feet) + 0.6), eye)
	_state("aim", stop != "", stop, delta)


## The point of the foe falls on the head or the chest of Wren on screen.
func _is_behind_her(feet: Vector3, camera: Camera3D) -> bool:
	var eye := camera.global_position
	if eye.distance_to(foe) < eye.distance_to(feet + Vector3.UP):
		return false
	var spot := camera.unproject_position(foe)
	var top := camera.unproject_position(feet + Vector3.UP * 1.7)
	var foot := camera.unproject_position(feet + Vector3.UP * 0.5)
	var half := absf(foot.y - top.y) * 0.18
	return spot.y > top.y and spot.y < foot.y and absf(spot.x - (top.x + foot.x) * 0.5) < half


# --- Lasting states ---


func _state(key: String, on: bool, by: String, delta: float) -> void:
	if on:
		var sums := totals[phase]
		sums[key] = float(sums.get(key, 0.0)) + delta
		var run: Dictionary = _since.get_or_add(key, {"time": 0.0, "by": "", "spot": _spot()})
		run["time"] += delta
		if by != "":
			run["by"] = by
		elif run["by"] == "" and (key == "near" or key == "body"):
			run["by"] = _pusher()
		return
	if _since.has(key):
		_close(key)


func _close(key: String) -> void:
	var run := _since[key]
	_since.erase(key)
	var rule: Array = STATES[key]
	var time: float = run["time"]
	if time < rule[1]:
		return
	var severity: int = rule[2]
	if time > maxf(float(rule[1]) * 4.0, 1.0):
		severity = maxi(severity - 1, 0)
	var by: String = run["by"] if run["by"] != "" else "qualcosa di non riconosciuto"
	_add(
		rule[0],
		severity,
		by,
		String(rule[3]) % [time, by],
		{"seconds": snappedf(time, 0.01)},
		run["spot"]
	)


func _close_all() -> void:
	for key: String in _since.keys():
		_close(key)


func _spot() -> Dictionary:
	var camera := get_viewport().get_camera_3d()
	return {
		"phase": phase,
		"place": place,
		"hero": _numbers(_hero.global_position),
		"facing": snappedf(_hero.visual.rotation.y, 0.001),
		"eye": _numbers(camera.global_position),
		"yaw": snappedf(_hero.camera_rig.yaw, 0.001),
		"pitch": snappedf(_hero.camera_rig.pitch, 0.001),
		"foe": _numbers(foe) if foe.is_finite() else [],
		"frame": played,
	}


func _add(
	kind: String, severity: int, subject: String, text: String, more: Dictionary, spot := {}
) -> void:
	var details: Dictionary = (_spot() if spot.is_empty() else spot).duplicate()
	details.merge(more)
	details["photo_from"] = details["eye"]
	details["photo_at"] = [details["hero"][0], details["hero"][1] + 1.2, details["hero"][2]]
	details.merge(extra)
	var at := Vector3(details["hero"][0], details["hero"][1], details["hero"][2])
	var known := _book.add(
		kind, severity as FindingBook.Severity, at, "%s, %s" % [phase, subject], text, details
	)
	# Of many equal ones the longest or the strongest tells the story.
	for measure: String in ["seconds", "share"]:
		if more.has(measure) and float(known["details"].get(measure, 0.0)) < float(more[measure]):
			known["details"] = details
			known["text"] = text


# --- What stands between ---


## The name of the solid thing between two points, or "".
func blocker(from: Vector3, to: Vector3) -> String:
	var best := ""
	var gap := INF
	for thing in _solids_now:
		if not thing.box.intersects_segment(from, to):
			continue
		var found := _index.hit(thing, from, to)
		if not found.is_empty() and from.distance_to(found["position"]) < gap:
			gap = from.distance_to(found["position"])
			best = "«%s»" % VisualIndex.name_of(thing)
	if best != "":
		return best
	var ray := PhysicsRayQueryParameters3D.create(from, to, 1, [_hero.get_rid()])
	var hit := _space().intersect_ray(ray)
	return "il terreno" if not hit.is_empty() and _is_ground(hit["collider"]) else ""


## Leaves are drawn on cards with holes: the cards are asked as if they were full.
func _leaves_between(from: Vector3, to: Vector3) -> String:
	for thing in _leafy_now:
		if not thing.box.intersects_segment(from, to):
			continue
		var cards := _cards_of(thing)
		var back := thing.place.affine_inverse()
		if not cards.intersect_segment(back * from, back * to).is_empty():
			return "«%s»" % VisualIndex.name_of(thing)
	return ""


func _cards_of(thing: VisualIndex.Thing) -> TriangleMesh:
	var mesh := thing.mesh
	if _leaves.has(mesh):
		return _leaves[mesh]
	var faces := PackedVector3Array()
	for surface in mesh.get_surface_count():
		if not VisualIndex.is_soft(thing) and not _index._see_through(thing.node, mesh, surface):
			continue
		var arrays := mesh.surface_get_arrays(surface)
		if arrays.is_empty() or arrays[Mesh.ARRAY_VERTEX] == null:
			continue
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_INDEX] == null:
			faces.append_array(vertices)
			continue
		for i: int in arrays[Mesh.ARRAY_INDEX]:
			faces.append(vertices[i])
	var solid: TriangleMesh = null
	if faces.size() >= 3:
		solid = TriangleMesh.new()
		if not solid.create_from_faces(faces):
			solid = null
	_leaves[mesh] = solid
	return solid


## What keeps the camera from its full distance: the first body behind Wren.
func _pusher() -> String:
	var camera := get_viewport().get_camera_3d()
	var from := _hero.global_position + Vector3.UP * PIVOT
	var to := from + camera.global_basis.z * 6.0
	var ball := SphereShape3D.new()
	ball.radius = 0.25
	var sweep := PhysicsShapeQueryParameters3D.new()
	sweep.shape = ball
	sweep.collision_mask = 1
	sweep.exclude = [_hero.get_rid()]
	sweep.transform.origin = from
	sweep.motion = to - from
	var share := _space().cast_motion(sweep)
	if share[1] >= 1.0:
		return "niente di vicino"
	sweep.transform.origin = from + sweep.motion * share[1]
	var hits := _space().intersect_shape(sweep, 1)
	if hits.is_empty():
		return "niente di vicino"
	var body := hits[0]["collider"] as Node
	if _is_ground(body):
		return "il terreno"
	var seen := _index.first_between(from, sweep.transform.origin + (to - from).normalized() * 0.6)
	return "«%s»" % (seen if seen != "" else "%s, che non si vede" % _readable(body))


func _readable(node: Node) -> String:
	var at := node
	while at != null and at.get_parent() != get_tree().root:
		if not String(at.name).begins_with("@") and not at is CollisionShape3D:
			return String(at.name)
		at = at.get_parent()
	return String(node.name)


func _gather(feet: Vector3) -> void:
	_gathered = feet
	_solids.clear()
	_leafy.clear()
	var area := AABB(feet - Vector3.ONE * GATHER, Vector3.ONE * GATHER * 2.0)
	var seen := {}
	for x in [-GATHER, 0.0, GATHER]:
		for z in [-GATHER, 0.0, GATHER]:
			for thing: VisualIndex.Thing in _index._cells.get(
				_index._cell(feet.x + x, feet.z + z), []
			):
				if seen.has(thing) or not thing.is_here() or not thing.box.intersects(area):
					continue
				seen[thing] = true
				if not VisualIndex.is_soft(thing):
					_solids.append(thing)
				if thing.box.size.y >= 1.5 and _cards_of(thing) != null:
					_leafy.append(thing)


## Few things stand where this frame looks: the others are not asked.
func _pick(feet: Vector3, eye: Vector3) -> void:
	var where := AABB(feet, Vector3.UP * 1.8).expand(eye).expand(feet + way * WAY)
	if foe.is_finite():
		where = where.expand(foe)
	where = where.grow(1.0)
	var inside := func(thing: VisualIndex.Thing) -> bool:
		return thing.is_here() and thing.box.intersects(where)
	_solids_now = _solids.filter(inside)
	_leafy_now = _leafy.filter(inside)


func _is_ground(body: Object) -> bool:
	return body == null or body.get_class() == "Terrain3D"


func _tall() -> float:
	return (_hero.body_shape.shape as CapsuleShape3D).height


func _space() -> PhysicsDirectSpaceState3D:
	return _hero.get_world_3d().direct_space_state


static func _numbers(at: Vector3) -> Array:
	return [snappedf(at.x, 0.01), snappedf(at.y, 0.01), snappedf(at.z, 0.01)]
