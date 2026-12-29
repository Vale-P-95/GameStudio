## What the three new places of the wider harbour cost: the kitchen gardens, the ropewalk and the
## lookout, looked at from close by, and the video memory each one takes for itself.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_zone.tscn -- <folder> [WxH] [memoria]
## With `memoria` nothing is timed: the places are taken away one after the other, and what the
## video card gets back is written in memoria.json.
extends "res://tools/misure/zona_costo.gd"

const PLACES: Dictionary[String, Array] = {
	"orti": ["Orti", "OrtiTerra", "Ortaggi", "OrtiErba"],
	"corderia": ["Corderia", "CorderiaTerra", "CorderiaErba"],
	"vedetta": ["Vedetta", "VedettaTerra", "VedettaErba"],
}
## Where Wren stands: x and z, and which way she looks.
const STANDS: Array[Vector4] = [
	Vector4(32.0, -53.6, 1.0, 0.35),
	Vector4(36.0, -45.0, 1.0, -0.2),
	Vector4(6.9, -34.5, 0.0, -1.0),
	Vector4(-21.5, -48.5, -1.0, -0.5),
]
## The ground is looked for between these heights.
const HIGH := 32.0
const LOW := 10.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.has("memoria"):
		super()
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	await _open_level()
	await _weigh()
	get_tree().quit()


func _find_voices() -> void:
	for title: String in PLACES:
		var changes: Array = []
		for path: String in PLACES[title]:
			changes.append([_level.get_node(path), &"visible", false])
		_say(title, changes)


## Its places are told above: there is nothing to look for.
func _worst_spots() -> Array[Vector4]:
	return []


func _more_spots(_spots: Array[Vector4]) -> Array[Vector4]:
	var spots: Array[Vector4] = []
	for stand in STANDS:
		var from := Vector3(stand.x, HIGH, stand.y)
		var query := PhysicsRayQueryParameters3D.create(
			from, Vector3(stand.x, LOW, stand.y), NarrowsPorto.WORLD_LAYER
		)
		var hit := _level.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty():
			_fail("niente terra in %s" % stand)
			continue
		var ground: Vector3 = hit["position"]
		spots.append(Vector4(ground.x, ground.y, ground.z, atan2(-stand.z, -stand.w)))
	return spots


## The picture of each place, to know what was measured.
func _compare(light: String, spot: Vector4) -> void:
	await RenderingServer.frame_post_draw
	var title := "zona_%s_%s" % [light, spot_name(spot).validate_filename()]
	_pictures[title] = get_viewport().get_texture().get_image()


func _weigh() -> void:
	var told := {}
	await _frames(60)
	var before := _held()
	told["tutto"] = before
	for title: String in PLACES:
		for path: String in PLACES[title]:
			_level.get_node(path).queue_free()
		await _frames(60)
		var after := _held()
		told[title] = snappedf(before - after, 0.1)
		before = after
	var file := FileAccess.open(_folder.path_join("memoria.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(told, "\t"))


static func _held() -> float:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / MB
