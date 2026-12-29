## What the new trees of the harbour cost against its pines, each kind looked at from close by, in
## the game as it is played (67%, FSR 2), and the video memory the new ones take.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_trees.tscn -- <folder> <WxH> [memoria]
## costi.md says how many ms the picture gains without each kind; the pictures show what was seen.
## With `memoria` nothing is timed: memoria.json tells the MB held with the new trees and those the
## card gets back when they go away.
extends "res://tools/godot/harbour_cost.gd"

const SHARE := 0.67
const TRIAL := "res://src/levels/narrows_porto/narrows_porto_alberi.tscn"
## How far from a tree she stands (m), how many ways round it are tried, how steep the way may be.
const AWAY := 11.0
const WAYS := 12
const STEEP := 2.5
const EYE := 1.6


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.has("memoria"):
		super()
		return
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	await _open_level()
	await _frames(60)
	var before := _held()
	_level.get_node("TrialTrees").queue_free()
	await _frames(60)
	var told := {"tutto": before, "alberi nuovi": snappedf(before - _held(), 0.1)}
	var file := FileAccess.open(_folder.path_join("memoria.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(told, "\t"))
	get_tree().quit()


static func _held() -> float:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / MB


func _open_level() -> void:
	_scene = TRIAL
	await super()
	_whole_scale = SHARE
	var viewport := get_viewport()
	viewport.msaa_3d = Viewport.MSAA_DISABLED
	viewport.scaling_3d_scale = SHARE
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2


func _find_voices() -> void:
	var groves: Array[ShorePlants] = [
		_level.get_node("TrialTrees"), _level.get_node("HarbourShore/Pines")
	]
	for grove in groves:
		var by_kind: Dictionary[String, Array] = {}
		for drawn: Node in grove.get_children():
			if not drawn is MeshInstance3D:
				continue
			for i in grove.planting.kinds.size():
				var root := grove.planting.places[i].origin
				if root.is_equal_approx((drawn as MeshInstance3D).position):
					var kind := grove.planting.kinds[i].get_slice("_", 0)
					by_kind.get_or_add(kind, []).append([drawn, &"visible", false])
					break
		for kind in by_kind:
			_say(kind, by_kind[kind])


## One tree of each kind, from the first side where nothing hides it.
func _worst_spots() -> Array[Vector4]:
	var spots: Array[Vector4] = []
	var done: Array[String] = []
	for path: String in ["TrialTrees", "HarbourShore/Pines"]:
		var planting: ShorePlanting = _level.get_node(path).planting
		for i in planting.kinds.size():
			var kind := planting.kinds[i].get_slice("_", 0)
			var spot := Vector4.INF if kind in done else _in_front_of(planting.places[i].origin)
			if spot != Vector4.INF:
				spots.append(spot)
				done.append(kind)
				print("HARBOUR|ALBERO|%s|%s" % [kind, spot_name(spot)])
	if done.size() < _voices.size():
		_fail("alberi senza un posto da cui guardarli: visti solo %s" % ", ".join(done))
	return spots


func _in_front_of(tree: Vector3) -> Vector4:
	for i in WAYS:
		var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / WAYS)
		var yaw := atan2(-way.x, -way.z)
		var from := tree - way * AWAY
		var ground := _ground_under(Vector4(from.x, from.y, from.z, yaw))
		if ground == Vector3.INF or absf(ground.y - tree.y) > STEEP:
			continue
		# To just before the trunk, which stops the ray itself.
		var query := PhysicsRayQueryParameters3D.create(
			ground + Vector3.UP * EYE, tree - way + Vector3.UP * EYE, NarrowsPorto.WORLD_LAYER
		)
		if _level.get_world_3d().direct_space_state.intersect_ray(query).is_empty():
			return Vector4(ground.x, ground.y, ground.z, yaw)
	return Vector4.INF


func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	# The place on the quay that every search adds has no tree of ours in it.
	return spots.slice(0, _voices.size())


## The picture of each place, to know what was measured.
func _compare(light: String, spot: Vector4) -> void:
	await RenderingServer.frame_post_draw
	var title := "albero_%s_%s" % [light, spot_name(spot).validate_filename()]
	_pictures[title] = get_viewport().get_texture().get_image()
