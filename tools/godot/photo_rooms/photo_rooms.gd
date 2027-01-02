extends Node3D
## Takes the pictures of a room for RoomPhoto: paint, lights and distance, as raw half floats that
## pack_photos.py turns into the files of the game.
##
## Usage: see photo_rooms.sh
## Arguments: the scene of the room, the RoomPhoto, an output folder.

const SURFACE := preload("res://tools/godot/photo_rooms/photo_surface.gdshader")
const CLOTH := preload("res://tools/godot/photo_rooms/photo_cloth.gdshader")
const PAINT_SIDE := 1024
const LIGHT_SIDE := 256
const NEAR := 0.03
const PAINT := 0
const SKY := 1
const FIRE := 2
const SUN := 3
const DISTANCE := 4
const SHINE := 5

var _view := SubViewport.new()
var _camera := Camera3D.new()
var _materials: Dictionary[ShaderMaterial, bool] = {}


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	PipelineWarmup.set_process(false)
	var photo: RoomPhoto = load(args[1])
	DirAccess.make_dir_recursive_absolute(args[2])
	_view.own_world_3d = true
	_view.use_hdr_2d = true
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_view)
	var picture := WorldEnvironment.new()
	picture.environment = Environment.new()
	picture.environment.background_mode = Environment.BG_COLOR
	picture.environment.background_color = Color.BLACK
	_view.add_child(picture)
	_camera.near = NEAR
	_camera.far = photo.far * 2.0
	_camera.cull_mask = LitRoom.ROOM_LAYER
	_view.add_child(_camera)
	var room: LitRoom = load(args[0]).instantiate()
	room.photo = null
	_view.add_child(room)
	get_tree().call_group(NearTextures.GROUP, &"fetch_now")
	for part: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
		for i in part.get_surface_override_material_count():
			var worn := part.get_surface_override_material(i) as ShaderMaterial
			if worn != null and not _materials.has(worn):
				worn.shader = CLOTH if worn.shader == LitRoom.CLOTH else SURFACE
				_materials[worn] = true
	_camera.make_current()
	await get_tree().process_frame
	var front := Basis(Vector3.RIGHT, Vector3.UP, Vector3.FORWARD)
	var shot := 0
	# The first time the shaders are still being made, and some surfaces are missing.
	await _shoot(args[2], 0, photo.fronts[0], front, photo.lens(photo.fronts[0]))
	for from in photo.fronts:
		_tell(&"onlooker", from)
		await _shoot(args[2], shot, from, front, photo.lens(from))
		shot += 1
	_tell(&"onlooker", photo.fronts[0])
	for from in photo.eyes:
		for which in RoomPhoto.FACES:
			var straight := Vector3(0.0, 0.0, RoomPhoto.FACE_HALF)
			await _shoot(args[2], shot, from, RoomPhoto.face(which), straight)
			shot += 1
	get_tree().quit()


func _shoot(folder: String, shot: int, from: Vector3, way: Basis, lens: Vector3) -> void:
	_camera.set_frustum(
		2.0 * lens.z * _camera.near, Vector2(lens.x, lens.y) * _camera.near, NEAR, _camera.far
	)
	_camera.transform = Transform3D(Basis(way.x, way.y, -way.z), from)
	await _save(folder, shot, "paint", PAINT, PAINT_SIDE)
	await _save(folder, shot, "distance", DISTANCE, PAINT_SIDE)
	await _save(folder, shot, "light0", SKY, LIGHT_SIDE)
	await _save(folder, shot, "light1", FIRE, LIGHT_SIDE)
	for hour in LitRoom.SUN_HOURS.size():
		_tell(&"room_hour", Vector3(hour, hour, 0.0))
		await _save(folder, shot, "light%d" % (2 + hour), SUN, LIGHT_SIDE)
	await _save(folder, shot, "light8", SHINE, LIGHT_SIDE)


func _save(folder: String, shot: int, title: String, what: int, side: int) -> void:
	_tell(&"photo", what)
	_view.size = Vector2i(side, side)
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := _view.get_texture().get_image()
	image.convert(Image.FORMAT_RGBAH)
	var file := FileAccess.open(folder.path_join("%02d_%s.raw" % [shot, title]), FileAccess.WRITE)
	file.store_buffer(image.get_data())


func _tell(what: StringName, value: Variant) -> void:
	for material in _materials:
		material.set_shader_parameter(what, value)
