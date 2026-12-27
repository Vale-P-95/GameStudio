## Puts every place of the game beside its concept picture: takes the in-game picture from the
## camera written in plates.json and makes a page with the pairs. It judges nothing: whoever
## reads the page fills in the checklist.
extends RefCounted

const Photographer := preload("res://tools/godot/playtester/photographer.gd")

const PLATES_PATH := "res://tools/godot/playtester/plates.json"
## Folders of the pictures, beside the page.
const SHOT_FOLDER := "gioco"
const CONCEPT_FOLDER := "tavole"
## Longest side of the copy of a concept picture on the page (px).
const CONCEPT_SIDE := 1280
const JPG_QUALITY := 0.88
const FAR := 4000.0
## On a software card nothing is drawn farther than this many times the distance of the subject.
const DRAFT_REACH := 1.6
const SETTLE := 8
const DRAFT_SETTLE := 3
## The clock sees a new light on its next frame, and moves the sun by itself.
const LIGHT_FRAMES := 3
## Rooms are built under the land, as the game does (m).
const ROOM_DEPTH := -400.0
const ROOM_FOV := 28.0
## The room is seen from above with the near walls taken away, as the interior plates draw it.
const ROOM_SIDES := {"front": Vector3(0.0, 0.75, 1.0), "corner": Vector3(1.0, 1.0, 1.0)}
## How far back the camera stands: 1 fits the whole room.
const ROOM_MARGIN := 1.0
## The camera looks at this share of the height of the room: the floor fills more of the view.
const ROOM_AIM := 0.2
## A camera closer than this to a wall sees only the wall (m).
const EYE_ROOM := 0.3
## A camera lower than this over the ground is inside it (m).
const EYE_HEIGHT := 0.5
## The ray may stop this share of the way before the point looked at: it has met the subject.
const SUBJECT_SHARE := 0.45
## Something met this close to the eye covers the view, however near the subject is (m).
const COVERED := 1.2
## How far, and in how many directions, the wall of a house is looked for around a camera (m).
const INSIDE_REACH := 12.0
const INSIDE_TURNS := 8

const LAND_NAMES := {
	"stillmere": "Stillmere",
	"cedar_deep": "Cedar Deep",
	"hollow_plains": "Hollow Plains",
	"eight_vales": "Eight Vales",
	"scrivenhold": "Scrivenhold",
	"narrows": "The Narrows",
	"floe": "Floe",
	"sentina": "La Sentina",
}
const CHECKLIST: Array[String] = ["forme", "materiali", "colori", "luce", "dettagli mancanti"]
const STYLE := """
body{font:16px/1.45 sans-serif;margin:24px;background:#f3ecdf;color:#33291f}
section{background:#fffaf0;border:1px solid #cdbb9a;border-radius:6px;padding:14px;margin:18px 0}
h3{margin:0 0 8px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0}img{width:100%;height:auto;display:block}figcaption{font-size:13px}
.doubt{color:#a33a1c}.none{padding:60px 12px;background:#e8dcc4;text-align:center}
.list{display:grid;grid-template-columns:auto 1fr;gap:6px 10px;margin-top:10px}
.list input[type=text]{width:100%;box-sizing:border-box;font:inherit;padding:3px 6px}
@media(max-width:700px){.pair{grid-template-columns:1fr}}
"""

var _world: Node3D
var _tree: SceneTree
var _camera: Camera3D
var _light := ""


## `world` is the open land, or the dungeon for the pictures of `sentina`.
func _init(world: Node3D) -> void:
	_world = world
	_tree = world.get_tree()


## The entries of plates.json, all or only those of a land; `main_only` keeps its main places.
static func load_plates(land := "", main_only := false) -> Array:
	return _read()["plates"].filter(
		func(plate: Dictionary) -> bool:
			return (land in ["", plate["land"]]) and (not main_only or plate.get("main", false))
	)


## The pictures that have no place in the game, each with its reason.
static func load_missing() -> Array:
	return _read()["missing"]


static func _read() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(PLATES_PATH))


## Takes the picture of every entry and returns the entries with "shot" and "picture" (the copy
## of the concept, cropped), both relative to `folder`. A room that does not open has "error".
func shoot(folder: String, plates: Array) -> Array:
	DirAccess.make_dir_recursive_absolute(folder.path_join(SHOT_FOLDER))
	DirAccess.make_dir_recursive_absolute(folder.path_join(CONCEPT_FOLDER))
	_open_camera()
	var out: Array = []
	for plate: Dictionary in plates:
		var pair := plate.duplicate(true)
		_copy_concept(folder, pair)
		if pair.has("room"):
			await _shoot_room(folder, pair)
		else:
			_camera.fov = pair["fov"]
			await _set_light(pair.get("light", ""))
			_aim(_vector(pair["eye"]), _vector(pair["look"]))
			await _take(folder, pair)
		print("plate %d of %d: %s" % [out.size() + 1, plates.size(), pair["id"]])
		out.append(pair)
	_camera.queue_free()
	return out


func _open_camera() -> void:
	_camera = Camera3D.new()
	_camera.far = FAR
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_world.add_child(_camera)
	_camera.make_current()
	for host in _tree.root.find_children("*", "PhantomCameraHost", true, false):
		host.process_mode = Node.PROCESS_MODE_DISABLED
	var hud := _world.get_node_or_null("Hud")
	if hud != null:
		hud.set("visible", false)
	# The plates show the place: Wren would hide it, or stand where nobody drew her.
	var wren: Variant = _world.get("player")
	if wren is Node3D:
		(wren as Node3D).visible = false
	if Photographer.is_software() and _world is StillmereWorld:
		Photographer.new(_world).make_draft(_camera)
	RenderingServer.render_loop_enabled = true


func _aim(eye: Vector3, look: Vector3) -> void:
	_camera.look_at_from_position(eye, look, Vector3.UP)
	_camera.far = FAR
	if Photographer.is_software():
		_camera.far = maxf(Photographer.DRAFT_FAR, eye.distance_to(look) * DRAFT_REACH)


func _set_light(preset: String) -> void:
	if preset in ["", _light] or not _world.has_method(&"apply_preset"):
		return
	if not _world.call(&"apply_preset", preset):
		push_warning("plate_shots: no light called %s here" % preset)
		return
	_light = preset
	# The game spreads the reflected sky over many frames: here it must be ready at once.
	(_world.get("environment") as Environment).sky.process_mode = Sky.PROCESS_MODE_QUALITY
	for i in LIGHT_FRAMES:
		await _tree.process_frame


func _take(folder: String, pair: Dictionary) -> void:
	await _tree.process_frame
	if _world is StillmereWorld and not pair.has("room"):
		for ring in (_world as StillmereWorld).ground.grass:
			ring.finish()
	for i in DRAFT_SETTLE if Photographer.is_software() else SETTLE:
		await _tree.process_frame
	await RenderingServer.frame_post_draw
	var shot := SHOT_FOLDER.path_join("%s.jpg" % pair["id"])
	_tree.root.get_texture().get_image().save_jpg(folder.path_join(shot), JPG_QUALITY)
	pair["shot"] = shot


## Builds the room far under the land, with its own light, and frees it after the picture.
func _shoot_room(folder: String, pair: Dictionary) -> void:
	var data := InteriorRoom.load_data()
	var id := StringName(String(pair["room"]))
	var room := InteriorRoom.new()
	room.position = Vector3.UP * ROOM_DEPTH
	_world.add_child(room)
	if not room.build(id, data):
		pair["error"] = "la stanza %s non si apre" % id
		room.queue_free()
		return
	room.set_cutaway(true)
	var air := room.get_node_or_null("Environment") as WorldEnvironment
	if air != null:
		_camera.environment = air.environment
		room.remove_child(air)
		air.queue_free()
	var sun: Variant = _world.get("sun")
	if sun is DirectionalLight3D:
		(sun as DirectionalLight3D).visible = false
	var size := _vector(data["rooms"][String(id)]["size"])
	var side: Vector3 = ROOM_SIDES[data["rooms"][String(id)].get("cam", "front")]
	var middle := room.position + Vector3.UP * size.z * ROOM_AIM
	var away := size.length() * 0.5 / sin(deg_to_rad(ROOM_FOV * 0.5)) * ROOM_MARGIN
	_camera.fov = ROOM_FOV
	_aim(middle + side.normalized() * away, middle)
	await _take(folder, pair)
	_camera.environment = null
	if sun is DirectionalLight3D:
		(sun as DirectionalLight3D).visible = true
	room.queue_free()


func _copy_concept(folder: String, pair: Dictionary) -> void:
	var picture := _load_picture(pair["plate"])
	if picture == null:
		return
	if pair.has("crop"):
		var part := Rect2(pair["crop"][0], pair["crop"][1], pair["crop"][2], pair["crop"][3])
		var size := Vector2(picture.get_size())
		picture = picture.get_region(Rect2i(Rect2(part.position * size, part.size * size)))
	var most := maxi(picture.get_width(), picture.get_height())
	if most > CONCEPT_SIDE:
		var share := float(CONCEPT_SIDE) / most
		picture.resize(
			roundi(picture.get_width() * share),
			roundi(picture.get_height() * share),
			Image.INTERPOLATE_LANCZOS
		)
	pair["picture"] = CONCEPT_FOLDER.path_join("%s.jpg" % pair["id"])
	picture.save_jpg(folder.path_join(pair["picture"]), JPG_QUALITY)


## The picture, or null when only its Git LFS pointer is here.
static func _load_picture(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	# A JPEG begins with these two bytes; a pointer is a few lines of text.
	if bytes.size() < 2 or bytes[0] != 0xFF or bytes[1] != 0xD8:
		return null
	var picture := Image.new()
	return picture if picture.load_jpg_from_buffer(bytes) == OK else null


## Checks the cameras without taking pictures, so it works without a graphics card. Returns a
## line for every camera in the ground, in a wall, or with something in front of the subject.
## Walls without collision and the leaves of the trees are not seen.
func check(plates: Array) -> PackedStringArray:
	var out := PackedStringArray()
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for plate: Dictionary in plates:
		if not FileAccess.file_exists(plate["plate"]):
			out.append("%s: manca la tavola %s" % [plate["id"], plate["plate"]])
		if plate.has("room"):
			if not rooms.has(plate["room"]):
				out.append("%s: la stanza %s non esiste" % [plate["id"], plate["room"]])
			continue
		var trouble := trouble_with(_vector(plate["eye"]), _vector(plate["look"]))
		if trouble != "":
			out.append("%s: %s" % [plate["id"], trouble])
		if not _has_light(plate.get("light", "")):
			out.append("%s: la luce %s non esiste" % [plate["id"], plate["light"]])
	return out


## What is wrong with a camera, or "".
func trouble_with(eye: Vector3, look: Vector3) -> String:
	if _world.has_method(&"height_at"):
		var ground: float = _world.call(&"height_at", eye.x, eye.z)
		if eye.y < ground + EYE_HEIGHT:
			return "camera nel terreno (%.1f m)" % (eye.y - ground)
	var space := _world.get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	ball.radius = EYE_ROOM
	var around := PhysicsShapeQueryParameters3D.new()
	around.shape = ball
	around.transform.origin = eye
	around.collision_mask = StillmereWorld.LAYER_WORLD
	if not space.intersect_shape(around, 1).is_empty():
		return "camera dentro un muro"
	if _is_inside(space, eye, look):
		return "camera chiusa dentro un oggetto"
	var ray := PhysicsRayQueryParameters3D.create(eye, look, StillmereWorld.LAYER_WORLD)
	var hit := space.intersect_ray(ray)
	if hit.is_empty():
		return ""
	var seen := eye.distance_to(hit["position"])
	var whole := eye.distance_to(look)
	if seen < COVERED or seen < whole * (1.0 - SUBJECT_SHARE):
		return "vista coperta dopo %.1f m su %.1f" % [seen, whole]
	return ""


## The walls are skins that only stop what comes from their front: a camera inside a house meets
## nothing on the way out, while a ray that comes back from there meets the wall. Most
## directions must agree, or one leaning plank would be enough.
func _is_inside(space: PhysicsDirectSpaceState3D, eye: Vector3, look: Vector3) -> bool:
	var ahead := (look - eye).normalized() * INSIDE_REACH
	var walls := 0
	for turn in INSIDE_TURNS:
		var end := eye + ahead.rotated(Vector3.UP, TAU * turn / INSIDE_TURNS)
		var out := PhysicsRayQueryParameters3D.create(eye, end, StillmereWorld.LAYER_WORLD)
		var back := PhysicsRayQueryParameters3D.create(end, eye, StillmereWorld.LAYER_WORLD)
		if space.intersect_ray(out).is_empty() and not space.intersect_ray(back).is_empty():
			walls += 1
	return walls * 2 > INSIDE_TURNS


func _has_light(preset: String) -> bool:
	var lighting: Variant = _world.get("lighting")
	return preset == "" or (lighting != null and lighting.presets.has(preset))


static func _vector(at: Array) -> Vector3:
	return Vector3(at[0], at[1], at[2])


## One page with the concept on the left, the game on the right and an empty checklist. Save it
## in the folder given to shoot(): the pictures are written relative to it.
static func to_html(pairs: Array) -> String:
	var page := "<!doctype html><html lang='it'><head><meta charset='utf-8'>"
	page += "<meta name='viewport' content='width=device-width'>"
	page += "<title>Tavole e gioco</title><style>%s</style></head><body>" % STYLE
	page += "<h1>Tavole e gioco: %d coppie</h1>" % pairs.size()
	page += "<p>A sinistra la tavola approvata, a destra il gioco. La lista è da compilare.</p>"
	var land := ""
	for pair: Dictionary in pairs:
		if pair["land"] != land:
			land = pair["land"]
			page += "<h2>%s</h2>" % String(LAND_NAMES.get(land, land)).xml_escape()
		page += _section(pair)
	return page + "</body></html>\n"


static func _section(pair: Dictionary) -> String:
	var out := "<section id='%s'>" % String(pair["id"]).xml_escape(true)
	out += "<h3>%s</h3>" % String(pair["zone"]).xml_escape()
	if pair.get("doubt", false):
		out += (
			"<p class='doubt'>Abbinamento incerto: %s</p>"
			% String(pair.get("why", "da confermare")).xml_escape()
		)
	var no_shot := String(pair.get("error", "foto non fatta"))
	out += "<div class='pair'>"
	out += _figure(pair.get("picture", ""), String(pair["plate"]).get_file(), "tavola assente")
	out += _figure(pair.get("shot", ""), "Nel gioco", no_shot)
	out += "</div><div class='list'>"
	for line in CHECKLIST:
		out += "<label><input type='checkbox'> %s</label>" % line
		out += "<input type='text' aria-label='Note su %s'>" % line
	return out + "</div></section>"


static func _figure(path: String, caption: String, absent: String) -> String:
	var inside := "<div class='none'>%s</div>" % absent.xml_escape()
	if path != "":
		inside = "<img loading='lazy' src='%s' alt=''>" % path.xml_escape(true)
	return "<figure>%s<figcaption>%s</figcaption></figure>" % [inside, caption.xml_escape()]
