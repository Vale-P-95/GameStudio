## What the sea of the harbour has in its hands: casks, crates and boards, the kegs that mark the
## nets, the nets themselves. Which, where and why is in data/cose_in_mare.json. They are there only
## while the water is alive (HarbourSea.alive), and go back to their places when the tide leaps from
## one hour to another.
class_name HarbourAfloat
extends Node3D

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
const STAKE := "res://assets/art/environments/narrows_porto/larice_marea.tres"
const ROPE_RADIUS := 0.012
## Farther than this (m) the ropes are not drawn.
const ROPE_SEEN := 32.0
## A rope is drawn again when its end has moved this much (m).
const MOVED := 0.02
## The places are looked for from this high (m).
const FROM_HIGH := 3.0
const STAKE_SINKS := 0.8
const STAKE_OVER := 0.22
const STAKE_RADIUS := 0.055
## Half the thickness of what stops her at a net on stakes (m).
const STOPS := 0.06

@export_file("*.json") var plan_path := "res://src/levels/narrows_porto/data/cose_in_mare.json"

var drift: SeaDrift
var nets: Array[SeaNet] = []
var things: Dictionary[String, DriftingBody] = {}
var plan: Dictionary

var _sea: HarbourSea
var _level: NarrowsPorto
var _last_level := 0.0
## For each rope: whose, where it is made fast, how long, its mesh, where its end was drawn.
var _ropes: Array[Dictionary] = []


func _ready() -> void:
	_level = get_parent() as NarrowsPorto
	_sea = get_node("../Sea")
	plan = JSON.parse_string(FileAccess.get_file_as_string(plan_path))


func _physics_process(_delta: float) -> void:
	if _sea.alive != (drift != null):
		if _sea.alive:
			_put_in()
		else:
			_take_out()
		return
	if drift == null:
		return
	if absf(_sea.level - _last_level) > TideWorks.ANOTHER_HOUR:
		_take_out()
		_put_in()
	_last_level = _sea.level
	for net in nets:
		_follow(net)


func _process(_delta: float) -> void:
	if drift == null:
		return
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	for rope in _ropes:
		var whose: DriftingBody = rope["whose"]
		var drawn: MeshInstance3D = rope["drawn"]
		var at := whose.get_global_transform_interpolated() * whose.tied_at
		var fast: Vector3 = rope["fast"]
		drawn.visible = at.distance_to(camera.global_position) < ROPE_SEEN
		if not drawn.visible or at.distance_to(rope["was"]) < MOVED:
			continue
		rope["was"] = at
		var line := TideWorks.line_of(at, fast, rope["long"])
		for i in line.size():
			var bed := _sea.bed_at(Vector2(line[i].x, line[i].z)) + ROPE_RADIUS
			if line[i].y < bed and i > 0:
				line[i].y = bed
		RaftWorks.lay(drawn.mesh, line, ROPE_RADIUS)


func _put_in() -> void:
	_last_level = _sea.level
	drift = SeaDrift.new()
	drift.name = "Drift"
	drift.set_up(_sea, _sea.stream)
	drift.wren = _level.player
	for room: Array in plan["sgombri"].values():
		drift.clear.append(Rect2(room[0], room[1], room[2] - room[0], room[3] - room[1]))
	add_child(drift)
	for spec: Dictionary in plan["cose"]:
		_put_thing(spec)
	for spec: Dictionary in plan["reti"]:
		_put_net(spec)


func _take_out() -> void:
	for child in get_children():
		child.queue_free()
	drift = null
	nets.clear()
	things.clear()
	_ropes.clear()


func _put_thing(spec: Dictionary) -> void:
	var at := Vector2(spec["posto"][0], spec["posto"][1])
	var turned := Basis(Vector3.UP, deg_to_rad(spec.get("gradi", 0.0)))
	var thing := drift.drop(spec["tipo"], Transform3D(turned, Vector3(at.x, 0.0, at.y)), true)
	var half := thing.stuff.size.y * 0.5
	thing.position.y = maxf(ground_at(at) + half + 0.03, _sea.level)
	thing.reset_physics_interpolation()
	things[spec["nome"]] = thing
	thing.tied_at = Vector3(thing.stuff.size.x * 0.5, 0.0, 0.0)
	for tie: Array in spec.get("cime", []):
		var fast := Vector3(tie[0], 0.0, tie[1])
		fast.y = tie[2] if tie[2] != null else _sea.bed_at(Vector2(fast.x, fast.z)) + 0.02
		thing.ties.append(Vector4(fast.x, fast.y, fast.z, tie[3]))
		_draw_rope(thing, fast, tie[3])


func _draw_rope(whose: DriftingBody, fast: Vector3, long: float) -> void:
	var worn: StandardMaterial3D = load(ROPE).duplicate()
	worn.albedo_color = RaftWorks.HEMP * 0.7
	var drawn := MeshInstance3D.new()
	drawn.mesh = ArrayMesh.new()
	drawn.material_override = worn
	drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(drawn)
	_ropes.append({"whose": whose, "fast": fast, "long": long, "drawn": drawn, "was": Vector3.INF})


func _put_net(spec: Dictionary) -> void:
	var net := SeaNet.new()
	net.name = spec["nome"]
	net.sea = _sea
	net.stream = _sea.stream
	net.wren = _level.player
	net.long = spec["lunga"]
	net.tall = spec["alta"]
	net.floats = spec.has("gavitello")
	net.set_meta(&"spec", spec)
	add_child(net)
	nets.append(net)
	if net.floats:
		_cast(net, spec)
	else:
		_hang(net, spec)


## A net held afloat by corks, from a ring in the rock to a keg.
func _cast(net: SeaNet, spec: Dictionary) -> void:
	var ring := Vector3(spec["anello"][0], spec["anello"][1], spec["anello"][2])
	var keg := things[spec["gavitello"]]
	net.held[0] = ring
	net.held[SeaNet.ALONG - 1] = keg.to_global(keg.tied_at)
	net.lay(ring, net.held[SeaNet.ALONG - 1])
	# A peg driven in a crack of the rock.
	add_child(_stake(Vector3(ring.x, ring.y - 0.15, ring.z), ring.y + 0.08, 7))
	# The net holds the keg as a rope of its own length.
	keg.ties.append(Vector4(ring.x, ring.y, ring.z, net.long))


func _follow(net: SeaNet) -> void:
	if not net.floats:
		return
	var keg := things[net.get_meta(&"spec")["gavitello"]]
	net.held[SeaNet.ALONG - 1] = keg.to_global(keg.tied_at)


## A net on stakes that the tide covers and leaves dry.
func _hang(net: SeaNet, spec: Dictionary) -> void:
	var stakes: Array = spec["pali"]
	var tops: Array[Vector3] = []
	var feet: Array[Vector3] = []
	for stake: Array in stakes:
		var foot := Vector3(stake[0], ground_at(Vector2(stake[0], stake[1])), stake[1])
		feet.append(foot)
		tops.append(Vector3(foot.x, feet[0].y + net.tall * spec["tesa"], foot.z))
	var body := StaticBody3D.new()
	body.name = spec["nome"] + "Pali"
	body.collision_layer = NarrowsZone.BODY_LAYER
	body.collision_mask = 0
	add_child(body)
	for i in tops.size():
		body.add_child(_stake(feet[i], tops[i].y + STAKE_OVER, i))
		if i == 0:
			continue
		var way := tops[i] - tops[i - 1]
		var box := BoxShape3D.new()
		box.size = Vector3(way.length() + STAKE_RADIUS, tops[i].y - feet[i].y + 0.4, STOPS * 2.0)
		var hold := CollisionShape3D.new()
		hold.shape = box
		hold.position = (tops[i] + feet[i - 1]) * 0.5
		hold.rotation.y = atan2(-way.z, way.x)
		body.add_child(hold)
	for i in tops.size():
		var knot := roundi(float(i) / (tops.size() - 1) * (SeaNet.ALONG - 1))
		net.held[knot] = tops[i]
		net.held[(SeaNet.DOWN - 1) * SeaNet.ALONG + knot] = feet[i] + Vector3.UP * 0.05
	net.lay(tops[0], tops[-1])


func _stake(foot: Vector3, top: float, number: int) -> MeshInstance3D:
	var chance := RandomNumberGenerator.new()
	chance.seed = 31 + number
	var low := foot + Vector3.DOWN * STAKE_SINKS
	var high := Vector3(foot.x, top, foot.z)
	high += Vector3(chance.randf_range(-0.05, 0.05), chance.randf_range(-0.05, 0.1), 0.0)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const SIDES := 10
	const RINGS := 9
	for i in RINGS + 1:
		var part := float(i) / RINGS
		var middle := low.lerp(high, part) - foot
		for k in SIDES + 1:
			var turn := TAU * k / SIDES
			var wide := STAKE_RADIUS * lerpf(1.1, 0.8, part)
			wide *= 1.0 + 0.06 * sin(turn * 3.0 + number + part * 5.0)
			# The head is worn round by the mallet.
			wide *= 0.72 if i == RINGS else 1.0
			var out := Vector3(cos(turn), 0.0, sin(turn))
			tool.set_color(Color.WHITE)
			tool.set_normal(out)
			tool.set_uv(Vector2(float(k) / SIDES * 0.34 + number * 0.37, part * (top - low.y)))
			tool.add_vertex(middle + out * wide)
	var row := SIDES + 1
	for i in RINGS:
		for k in SIDES:
			var a := i * row + k
			for corner: int in [a, a + 1, a + row, a + 1, a + row + 1, a + row]:
				tool.add_index(corner)
	var last := RINGS * row
	for k in range(1, SIDES - 1):
		for corner: int in [last, last + k, last + k + 1]:
			tool.add_index(corner)
	tool.generate_tangents()
	var drawn := MeshInstance3D.new()
	drawn.mesh = tool.commit()
	drawn.material_override = load(STAKE)
	drawn.position = foot
	return drawn


## The solid ground at a spot, under anything higher than a low beam (m).
func ground_at(spot: Vector2) -> float:
	var from := Vector3(spot.x, FROM_HIGH, spot.y)
	var asks := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * 20.0, NarrowsPorto.WORLD_LAYER
	)
	var hit := _level.get_world_3d().direct_space_state.intersect_ray(asks)
	return hit["position"].y if not hit.is_empty() else _sea.bed_at(spot)
