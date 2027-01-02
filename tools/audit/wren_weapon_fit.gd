extends SceneTree
## Checks that no weapon Wren carries goes through her body or coat, and that
## both hands of a two-handed stance are on it. Runs the test range with each
## weapon, outfit and main pose and measures the posed, skinned mesh.
##
## godot --path . --fixed-fps 60 -s res://tools/audit/wren_weapon_fit.gd --
##     [weapon=punt_pole,...] [outfit=default,...] [shots=/tmp/dir]

const W := "res://src/resources/weapons/"
const OUTFITS := "res://src/resources/equipment/outfits/outfit_%s.tres"
const RANGE := "res://src/levels/test_range/test_range.tscn"
const PIECES := 48
## Degrees of bend a wrist can take.
const WRIST_LIMIT := 70.0
## Around a hand the haft is inside the fist and the sleeve.
const HAND_CLEAR := 0.13
const POSES: Array[String] = [
	"idle", "walk", "run", "sprint", "guard", "light", "heavy", "reach", "pickup"
]

var _weapons: Array = [
	"punt_pole",
	"pole_billhook",
	"marsh_fork",
	"serpent_blade",
	"reed_sickle",
	"hunting_bow",
]
var _outfits: Array = ["default", "cedar", "cold", "fever", "narrows", "scriven", "water"]
var _poses: Array = POSES
var _faces := {}
var _shots := ""
var _level: Node
var _player: Node
var _rig: Node
var _animator: Node
var _skeleton: Skeleton3D
var _camera: Camera3D


func _initialize() -> void:
	# The old body and its weapons: with the realistic Wren they are not loaded at all.
	ProjectSettings.set_setting(RealWren.SETTING, false)
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair[0] == "weapon":
			_weapons = Array(pair[1].split(","))
		elif pair[0] == "outfit":
			_outfits = Array(pair[1].split(","))
		elif pair[0] == "pose":
			_poses = Array(pair[1].split(","))
		elif pair[0] == "shots":
			_shots = pair[1]
			DirAccess.make_dir_recursive_absolute(_shots)
	_run.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
		await process_frame


func _run() -> void:
	root.disable_3d = true
	_level = (load(RANGE) as PackedScene).instantiate()
	root.add_child(_level)
	await _frames(5)
	for node in root.find_children("*", "", true, false):
		if String(node.name).contains("PresetScreen"):
			node.queue_free()
	paused = false
	for node in root.find_children("*", "Node", true, false):
		var script: Script = node.get_script()
		if script != null and script.resource_path.contains("phantom_camera_host"):
			node.process_mode = Node.PROCESS_MODE_DISABLED
	for layer in root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	_player = _level.find_child("Player")
	_player.read_device_input = false
	_skeleton = _player.find_children("*", "Skeleton3D", true, false)[0]
	_rig = _player.find_children("*", "EquipmentRig", true, false)[0]
	_animator = _player.find_child("PlayerAnimator")
	_bone_at("DEF-hand.R")
	_bone_at("DEF-hand.L")
	_bone_at("DEF-forearm.R")
	_bone_at("DEF-forearm.L")
	_camera = Camera3D.new()
	_camera.fov = 38.0
	root.add_child(_camera)
	var worst := 0
	for outfit: String in _outfits:
		_rig.apply_outfit(load(OUTFITS % outfit))
		for weapon: String in _weapons:
			var stats: Resource = _player.stats.duplicate()
			var carried: Array[Weapon] = [load(W + weapon + ".tres")]
			var other: String = "serpent_blade" if weapon != "serpent_blade" else "punt_pole"
			carried.append(load(W + other + ".tres"))
			stats.melee_weapons = carried
			_player.stats = stats
			_player.equip(0)
			_player.weapon_drawn = true
			for pose: String in _poses:
				var found: Dictionary = await _measure(outfit, weapon, pose)
				for key: String in found:
					print("FIT %s %s %s %s %s" % [outfit, weapon, pose, key, found[key]])
					worst += 1
	print("FIT done, %d findings" % worst)
	quit(0)


func _reset() -> void:
	var input: Object = _player.input
	input.move = Vector2.ZERO
	input.sprint = false
	input.walking = false
	input.block_held = false
	await _frames(70)
	_player.global_position = Vector3.ZERO + Vector3(0, 0.05, 0)
	_player.stamina.configure(_player.stats)
	await _frames(20)


## The worst of a pose: what goes through the body and how far a hand is off.
func _measure(outfit: String, weapon: String, pose: String) -> Dictionary:
	await _reset()
	var input: Object = _player.input
	var samples := 4
	var gap := 9
	match pose:
		"walk":
			input.walking = true
			input.move = Vector2(0, -1)
		"run":
			input.move = Vector2(0, -1)
		"sprint":
			input.move = Vector2(0, -1)
			input.sprint = true
		"guard":
			input.block_held = true
		"light":
			input.attack_light_pressed = true
			samples = 7
			gap = 5
		"heavy":
			input.attack_heavy_pressed = true
			samples = 8
			gap = 7
		"reach", "pickup":
			_rig.set_hands_free(true)
			_animator.set_hands_free(true)
			_animator.gesture(StringName(pose), 1.0)
			gap = 14
	if pose != "light" and pose != "heavy" and pose != "reach" and pose != "pickup":
		await _frames(45)
	else:
		await _frames(2)
	var worst := {}
	var shot_value := -1.0
	for i in samples:
		await _frames(gap)
		var two_hands: bool = _player.current_weapon().family.id == &"pole" and pose == "guard"
		var seen: Dictionary = _check(two_hands)
		var value := 0.0
		for key: String in seen:
			value += seen[key]
			worst[key] = maxf(worst.get(key, 0.0), seen[key])
		if _shots != "" and (value > shot_value or i == 0):
			shot_value = value
			await _shot("%s/%s_%s_%s" % [_shots, outfit, weapon, pose])
	if pose == "reach" or pose == "pickup":
		_rig.set_hands_free(false)
		_animator.set_hands_free(false)
	for key: String in worst.keys():
		worst[key] = "%.0f %s" % [worst[key], "deg" if key.begins_with("wrist") else "cm"]
	return worst


func _shot(path: String) -> void:
	var at: Vector3 = _player.global_position
	var fwd: Vector3 = _player.facing()
	var side := fwd.cross(Vector3.UP)
	root.disable_3d = false
	var views := {"front": fwd * 2.4 + side * 1.4, "back": -fwd * 2.2 - side * 1.5}
	for view: String in views:
		_camera.global_position = at + views[view] + Vector3(0, 1.45, 0)
		_camera.look_at(at + Vector3(0, 0.9, 0))
		_camera.make_current()
		await process_frame
		await process_frame
		root.get_texture().get_image().save_png("%s_%s.png" % [path, view])
	root.disable_3d = true


## Where a bone is after the skeleton modifiers (read from the skeleton, the
## pose is the one of the clip alone).
func _bone_at(bone: String) -> Vector3:
	var at := _skeleton.get_node_or_null("Fit_" + bone.validate_node_name()) as BoneAttachment3D
	if at == null:
		at = BoneAttachment3D.new()
		at.name = "Fit_" + bone.validate_node_name()
		at.bone_name = bone
		_skeleton.add_child(at)
	return at.global_position


## Angle between the forearm and the hand, degrees.
func _wrist_bend(side: String) -> float:
	var elbow := _bone_at("DEF-forearm." + side)
	var wrist := _bone_at("DEF-hand." + side)
	var hand := _skeleton.get_node("Fit_" + ("DEF-hand." + side).validate_node_name()) as Node3D
	return rad_to_deg((wrist - elbow).angle_to(hand.global_basis.y))


## Body meshes as they are posed now, each with the transform to the world.
func _bodies() -> Array:
	var out := []
	for child in _skeleton.get_children():
		var mesh := child as MeshInstance3D
		if mesh == null or not mesh.is_visible_in_tree() or mesh.skin == null:
			continue
		var baked := mesh.bake_mesh_from_current_skeleton_pose()
		out.append([baked.generate_triangle_mesh(), mesh.global_transform.affine_inverse()])
	return out


## The line along the longest side of a weapon model, in the world.
func _axis(model: Node3D) -> PackedVector3Array:
	var box := AABB()
	var first := true
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null or not mesh.is_visible_in_tree():
			continue
		var here := (
			model.global_transform.affine_inverse() * mesh.global_transform * mesh.get_aabb()
		)
		box = here if first else box.merge(here)
		first = false
	if first:
		return PackedVector3Array()
	var axis := box.get_longest_axis_index()
	var a := box.get_center()
	var b := a
	a[axis] = box.position[axis]
	b[axis] = box.end[axis]
	return PackedVector3Array([model.global_transform * a, model.global_transform * b])


## The edges of a weapon's triangles where they are now, in the world.
func _edges(model: Node3D) -> Array:
	var out := []
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null or not mesh.is_visible_in_tree():
			continue
		if not _faces.has(mesh.mesh):
			_faces[mesh.mesh] = mesh.mesh.get_faces()
		var faces: PackedVector3Array = _faces[mesh.mesh]
		var at := mesh.global_transform
		for i in range(0, faces.size(), 3):
			out.append(PackedVector3Array([at * faces[i], at * faces[i + 1]]))
			out.append(PackedVector3Array([at * faces[i + 1], at * faces[i + 2]]))
	return out


func _check(two_hands: bool) -> Dictionary:
	var found := {}
	var bodies := _bodies()
	var hands := [_bone_at("DEF-hand.R"), _bone_at("DEF-hand.L")]
	for side: String in ["R", "L"]:
		var bend := _wrist_bend(side)
		if bend > WRIST_LIMIT:
			found["wrist_" + side] = bend
	for holder in [
		_rig.hand_mount,
		_rig.slot(_rig.off_hand_bone),
		_rig.slot(_rig.back_bone),
		_rig.slot(_rig.hip_bone)
	]:
		if holder == null:
			continue
		var held: bool = holder == _rig.hand_mount or String(holder.name).contains("hand")
		var where := (
			"in_hand" if held else ("back" if holder == _rig.slot(_rig.back_bone) else "hip")
		)
		for child in holder.get_children():
			if (
				not child.is_in_group(&"weapon_visual")
				and not child.is_in_group(WeaponVisual.GROUP)
			):
				continue
			if not (child as Node3D).is_visible_in_tree():
				continue
			var line := _axis(child)
			if line.is_empty():
				continue
			var length := line[0].distance_to(line[1])
			var along := line[0].direction_to(line[1])
			# The real surface of the weapon against the body: every edge of
			# its triangles, gathered in pieces along its length.
			var crossed := {}
			for edge: PackedVector3Array in _edges(child as Node3D):
				var mid := (edge[0] + edge[1]) * 0.5
				if (
					held
					and hands.any(func(h: Vector3) -> bool: return h.distance_to(mid) < HAND_CLEAR)
				):
					continue
				var piece := int((mid - line[0]).dot(along) / length * PIECES)
				if crossed.has(piece):
					continue
				for body in bodies:
					var local: Transform3D = body[1]
					var mesh := body[0] as TriangleMesh
					if not mesh.intersect_segment(local * edge[0], local * edge[1]).is_empty():
						crossed[piece] = true
						var f: Vector3 = _player.facing()
						var r: Vector3 = mid - _player.global_position
						print(
							(
								"HIT %s %s side %.2f up %.2f fwd %.2f along %d"
								% [
									where,
									child.name,
									r.dot(f.cross(Vector3.UP)),
									r.y,
									r.dot(f),
									piece
								]
							)
						)
						break
			var through := float(crossed.size())
			var step_length := length / PIECES
			if through > 0.0:
				found[where + "_through"] = maxf(
					found.get(where + "_through", 0.0), through * step_length * 100.0
				)
			if holder == _rig.hand_mount:
				var grip := Geometry3D.get_closest_point_to_segment(hands[0], line[0], line[1])
				if grip.distance_to(hands[0]) > 0.12:
					found["right_hand_off"] = grip.distance_to(hands[0]) * 100.0
				var left := Geometry3D.get_closest_point_to_segment(hands[1], line[0], line[1])
				if two_hands and left.distance_to(hands[1]) > 0.12:
					found["left_hand_off"] = left.distance_to(hands[1]) * 100.0
	return found
