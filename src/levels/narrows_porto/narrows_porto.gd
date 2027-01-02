## The new harbour of The Narrows as a greybox to walk in: true sizes, collisions, no art. It is a
## test place apart from the land in the game, which it does not touch. Everything comes from
## data/porto_grigio.json, written by tools/blender/narrows_porto/esporta.py from the one plan.
##
## The camera is over Wren's shoulder: the view is chosen in the options (Game) or while playing:
## B the next view, mouse wheel nearer and farther, K and L Wren nearer to the middle and to the
## left, N the next place. On the gamepad the view changes with Select.
## H changes the light (LIGHTS), J lets the hours run and stops them, Y tries the tide (TideKeeper).
class_name NarrowsPorto
extends Node3D

## She rested at `poi_id` and the light is now `preset_name` (PlayKit saves).
signal rested(poi_id: String, preset_name: String)

const HarbourOccluders := preload("harbour_occluders.gd")
const ShapePieces := preload("shape_pieces.gd")
const PLAYER := preload("res://src/gameplay/player/player.tscn")
const LAYOUT := "res://src/levels/narrows_porto/data/porto_grigio.json"
const SURFACE := preload("res://src/levels/narrows_porto/greybox.gdshader")
## The lights that are ready, by preset of data/porto_luci.json, and what the player reads.
const LIGHTS: Dictionary[String, String] = {
	"narrows_noon": "Mezzogiorno", "narrows_dusk": "Tramonto"
}
## Real minutes of a day while the hours run.
const RUNNING_DAY := 6.0
const WORLD_LAYER := 1
## Only her feet find the steps of the stairs: body and camera go on a smooth slope over their
## edges, or each riser would stop her for a moment.
const STEP_LAYER := 1 << 8
## How far (m) over and under the body's slope a foot may look for its step: a long stride on the
## steepest stair.
const STEP_REACH := 0.55
## How far a turn of the wheel moves the camera (m), and between which distances.
const DISTANCE_STEP := 0.15
const DISTANCES := Vector2(1.5, 7.0)
## How far a press moves Wren in the width of the picture, and between which places.
const PLACE_STEP := 0.01
const PLACES := Vector2(0.25, 0.5)
## Wren falls into the sea when she is this far under its surface (m).
const DROWNS := 1.2
## The deepest water (m) she is brought back to: well short of DROWNS, or she would drown again.
const FIRM_DEPTH := 0.6
## After "--" on the command line it turns the tide on, for whatever tool opens the harbour.
const TIDE_WORD := "tide=1"
## The same for the water that moves her and what floats (HarbourSea.alive).
const ALIVE_WORD := "acqua_viva"
## She is not put in a place with more water than this over it (m): her feet wet, no more.
const WET_FEET := 0.2
## A place is reached within this distance (m).
const PLACE_NEAR := 5.0
## Parts of the shadow map of the lamps, each shared out by itself.
const SHADOW_QUARTERS := 4

## Between the rungs of a ladder (m).
const RUNG_GAP := 0.3
## The camera turns behind her in this time (s) when she starts down from the top of a ladder: that
## is, with her feet nearer to it than this (m).
const HATCH_TURN := 0.45
const HATCH_NEAR := 1.2

## Seconds the words about camera and light stay on screen after a change.
const WORDS_TIME := 7.0
const CHART := "res://src/levels/narrows_porto/data/harbour_chart.json"

@export var with_player := true
## The views to choose from, and the one of the start.
@export var views: Array[CameraView] = []
@export var first_view := 0
## Place where Wren starts, a name of "luoghi" in the layout.
@export var start_place := "Spiaggia"
## Pitch of the camera when she is put somewhere (degrees).
@export var start_pitch := -7.4
## Whether the sea follows the tide: off until Valerio approves it (D-141).
@export var with_tide := false
## The light of the start, one of LIGHTS.
@export var current_preset := "narrows_noon"
## File of the lights, read by DayNightCycle.
@export_file("*.json") var lighting_path := "res://src/levels/narrows_porto/data/porto_luci.json"
## How far from the camera the sun throws shadows (m): the whole harbour and the arch.
@export var shadow_distance := 130.0
## How soft the edge of a shadow is. The sun has no width (light_angular_distance): on the PC that
## left steps and dots in the shadows, and let the low sun into rooms it does not reach.
@export var sun_shadow_blur := 1.0
## Colours of the greybox by material name.
@export var tints: Dictionary[String, Color] = {}

var data: Dictionary = {}
## What the occlusion culling of the walls was built from (see HarbourOccluders.add).
var occluded: Dictionary = {}
var player: Player
var audio: HarbourAudio
## The view in use: a copy, so that the wheel does not change the one it comes from.
var view: CameraView
var tide: TideKeeper
## What DayNightCycle asks of a land.
var sun: DirectionalLight3D
var environment: Environment
var lighting: StillmereLighting

var _view_index := 0
var _place := ""
var _high_quality := true
## How the screen shared out the shadow map of the lamps before this land.
var _shares_before: Array[Viewport.PositionalShadowAtlasQuadrantSubdiv] = []
## Last place where she stood firm, where she comes back after a fall into the sea.
var _firm := Transform3D.IDENTITY
var _hatch_time := 0.0
var _hatch_yaw := NAN
var _words_left := 0.0
var _floors: HarbourFloors

@onready var _clock: DayNightCycle = $DayNightCycle
@onready var _sea: HarbourSea = $Sea
@onready var _open_sky: OpenSky = $OpenSky
@onready var _words: Label = %Words
@onready var _place_words: Label = %PlaceWords


func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	_build()
	_fill_sea()
	_light()
	LanternShade.settle(self)
	_share_shadow_map()
	_stand_ladders()
	_hide_what_walls_cover()
	if not with_player:
		$Overlay.visible = false
		return
	player = PLAYER.instantiate()
	add_child(player)
	welcome(player)
	_sea.welcome(player)
	_start_playing()


## Camera, first place, prints on the sand, sounds and pause menu, once Wren is in.
func _start_playing() -> void:
	($Sand as HarbourSand).walker = player
	($Sand as HarbourSand).floor_at = ground_floor
	choose_view(first_view if first_view > 0 else GameSession.camera.view, true)
	GameSession.camera.view_changed.connect(choose_view)
	go_to(start_place)
	audio = HarbourAudio.new()
	audio.name = "HarbourAudio"
	add_child(audio)
	audio.set_up(self, _clock)
	_floors = HarbourFloors.new(data["pezzi"], audio.said["passi"])
	var inn := HarbourRest.new()
	inn.name = "HarbourRest"
	inn.set_up(self)
	add_child(inn)
	var chart := ChartScreen.new()
	chart.name = "Chart"
	chart.set_up(CHART, player, data["luoghi"], _sea.level)
	add_child(chart)
	add_child(PauseMenu.new())
	GameSession.graphics.apply_picture(get_viewport(), self)


## What is under `at`, for the steps (PlayerSounds).
func ground_floor(at: Vector3) -> String:
	return _floors.under(get_world_3d().direct_space_state, at, WORLD_LAYER) if _floors else ""


func _exit_tree() -> void:
	get_viewport().use_occlusion_culling = false
	for quarter in _shares_before.size():
		get_viewport().set_positional_shadow_atlas_quadrant_subdiv(quarter, _shares_before[quarter])
	_shares_before.clear()


## Occlusion culling: walls, roofs and far rocks, made simple, hide what stands behind them.
func _hide_what_walls_cover() -> void:
	var holder := Node3D.new()
	holder.name = "Occluders"
	add_child(holder)
	var solid := _solid_meshes()
	var in_pieces := solid.filter(
		func(drawn: MeshInstance3D) -> bool: return drawn.has_meta(ShapePieces.FACES)
	)
	for shape: MeshInstance3D in in_pieces:
		shape.mesh = ShapePieces.whole_of(shape)
	occluded = HarbourOccluders.add(holder, solid)
	for shape: MeshInstance3D in in_pieces:
		shape.mesh = null
	get_viewport().use_occlusion_culling = true


## The opaque shapes that hide: the grey pieces, the shadow shapes of the finished corners and of
## the rooms (walls and roofs made simple) and the far rocks of the cliff. Plants stay out: their
## shadow shapes are fuller than what is seen.
func _solid_meshes() -> Array:
	var meshes: Array = find_children("Drawn_*", "MeshInstance3D", false, false)
	var makers: Array = find_children("*", "FinishedCorner", false, false)
	makers.append_array(find_children("*", "LitRoom", false, false))
	for maker: Node in makers:
		for drawn: MeshInstance3D in maker.find_children("*", "MeshInstance3D", true, false):
			if drawn.name.begins_with(ShapePieces.PIECE):
				continue
			if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
				meshes.append(drawn)
	var rocks := get_node_or_null("HarbourShore/Rocks")
	if rocks != null:
		for drawn: MeshInstance3D in rocks.find_children("*", "MeshInstance3D", true, false):
			if drawn.visibility_range_begin > 0.0:
				meshes.append(drawn)
	return meshes


func _physics_process(delta: float) -> void:
	if player == null:
		return
	# Where the water holds her up she swims.
	if player.global_position.y < _sea.level - DROWNS and not _sea.alive:
		_put(_firm.origin, player.visual.rotation.y)
		_hide_jump()
	elif player.is_on_floor() and player.state == Player.State.MOVE and _is_firm():
		_firm = player.global_transform
	_note_place()
	_words_left -= delta
	_words.visible = _words_left > 0.0
	_look_down_the_hatch(delta)


func _unhandled_input(event: InputEvent) -> void:
	if player == null:
		return
	var key := event as InputEventKey
	var button := event as InputEventMouseButton
	var pad := event as InputEventJoypadButton
	if key != null and key.pressed:
		match key.physical_keycode:
			KEY_B when not key.echo:
				GameSession.camera.step_view()
			KEY_N when not key.echo:
				go_to(_next_place())
				_hide_jump()
			KEY_H when not key.echo:
				next_light()
			KEY_J when not key.echo:
				_clock.day_minutes = 0.0 if _clock.day_minutes > 0.0 else RUNNING_DAY
			KEY_Y when not key.echo:
				tide.active = not tide.active
				_say_view()
			KEY_K:
				nudge_view(0.0, PLACE_STEP)
			KEY_L:
				nudge_view(0.0, -PLACE_STEP)
	elif button != null and button.pressed:
		if button.button_index == MOUSE_BUTTON_WHEEL_UP:
			nudge_view(-DISTANCE_STEP, 0.0)
		elif button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			nudge_view(DISTANCE_STEP, 0.0)
	elif pad != null and pad.pressed and pad.button_index == JOY_BUTTON_BACK:
		GameSession.camera.step_view()


## Puts the camera in view `index` of `views`, counting around.
func choose_view(index: int, at_once := false) -> void:
	_view_index = wrapi(index, 0, views.size())
	view = views[_view_index].duplicate()
	player.camera_rig.use_view(view, at_once)
	_say_view()


## Called by GraphicsSettings: soft shadows need many samples, or they turn into dots.
func apply_quality(high: bool) -> void:
	_high_quality = high
	sun.shadow_blur = sun_shadow_blur
	_filter_shadows()


## One step below the softest by day, where it is hardly seen and saves 1,5-4 ms (chosen by Valerio,
## 29/12: by day only). With a low sun it was already so; by night the softest stay.
func _filter_shadows() -> void:
	var quality := RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	if _high_quality:
		quality = RenderingServer.SHADOW_QUALITY_SOFT_HIGH
		if not _open_sky.visible and not DayNightCycle.is_day(_clock.time_of_day):
			quality = RenderingServer.SHADOW_QUALITY_SOFT_ULTRA
	RenderingServer.directional_soft_shadow_filter_set_quality(quality)


## The light after this one.
func next_light() -> void:
	show_light(LIGHTS.keys()[(LIGHTS.keys().find(current_preset) + 1) % LIGHTS.size()])


## Moves the clock to one of LIGHTS and stops it there.
func show_light(preset: String) -> void:
	current_preset = preset
	_clock.day_minutes = 0.0
	_clock.jump_to(preset)
	tide.follow(preset)
	if view != null:
		_say_view()


## Moves the camera `farther` (m), and Wren by `aside` in the width of the picture.
func nudge_view(farther: float, aside: float) -> void:
	view.slow_distance = clampf(view.slow_distance + farther, DISTANCES.x, DISTANCES.y)
	view.fast_distance = clampf(view.fast_distance + farther, DISTANCES.x, DISTANCES.y)
	view.narrow_distance = clampf(view.narrow_distance + farther, DISTANCES.x, DISTANCES.y)
	view.slow_place = clampf(view.slow_place + aside, PLACES.x, PLACES.y)
	view.fast_place = clampf(view.fast_place + aside, PLACES.x, PLACES.y)
	player.camera_rig.use_view(view)
	_say_view()


## Puts Wren in the place called `place`, looking at what it is there for. Where the tide covers it,
## in the nearest one it leaves dry.
func go_to(place: String) -> void:
	if _sea.level - point_of(data["luoghi"][place]["punto"]).y > WET_FEET:
		place = dry_place(point_of(data["luoghi"][place]["punto"]))
	var spot: Dictionary = data["luoghi"][place]
	_put(point_of(spot["punto"]), deg_to_rad(spot["gradi"]))
	_place = place
	_place_words.text = place


## The place nearest to `at` that stands over the sea of now.
func dry_place(at: Vector3) -> String:
	var best := ""
	var near := INF
	for place: String in data["luoghi"]:
		var spot := point_of(data["luoghi"][place]["punto"])
		if spot.y > _sea.level and spot.distance_to(at) < near:
			near = spot.distance_to(at)
			best = place
	return best


## Where she would be brought back may be under water now.
func _keep_firm(level: float) -> void:
	if player == null:
		return
	if _firm.origin.y < level - FIRM_DEPTH:
		_firm.origin = point_of(data["luoghi"][dry_place(_firm.origin)]["punto"])
	if player.spawn_point.origin.y < level - FIRM_DEPTH:
		player.spawn_point.origin = _firm.origin + Vector3.UP * 0.1


## Lets the feet of `wren`, already in the tree, find the steps.
static func welcome(wren: Player) -> void:
	for planter: FootPlanter in wren.find_children("*", "FootPlanter", true, false):
		planter.step_mask = STEP_LAYER
		planter.follow_steps = true
		planter.max_raise = STEP_REACH
		planter.max_drop = STEP_REACH


## A position written in the layout.
static func point_of(numbers: Array) -> Vector3:
	return Vector3(numbers[0], numbers[1], numbers[2])


func _put(at: Vector3, yaw: float) -> void:
	player.global_position = at + Vector3.UP * 0.1
	player.velocity = Vector3.ZERO
	player.spawn_point = player.global_transform
	_firm.origin = at
	player.visual.rotation.y = yaw
	player.reset_physics_interpolation()
	player.traversal.forget_fall()
	player.camera_rig.yaw = yaw
	player.camera_rig.pitch = deg_to_rad(start_pitch)
	player.camera_rig.snap()


## Covers the screen if the place she was just put in is not all there yet.
func _hide_jump() -> void:
	if PaintWarmup.is_missing_something(get_tree()):
		ScreenFade.cover(get_tree()).lift_over(self)


## True with ground all around her feet, and no deep water: not on the very edge she is about to
## fall from, nor where she is about to drown.
func _is_firm() -> bool:
	if player.global_position.y < _sea.level - FIRM_DEPTH:
		return false
	var space := get_world_3d().direct_space_state
	for way: Vector3 in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		var from := player.global_position + way * 0.6 + Vector3.UP * 0.5
		var query := PhysicsRayQueryParameters3D.create(
			from, from + Vector3.DOWN, player.collision_mask
		)
		if space.intersect_ray(query).is_empty():
			return false
	return true


func _next_place() -> String:
	var names: Array = data["luoghi"].keys()
	return names[wrapi(names.find(_place) + 1, 0, names.size())]


func _note_place() -> void:
	var near := PLACE_NEAR
	for place: String in data["luoghi"]:
		var gap := point_of(data["luoghi"][place]["punto"]).distance_to(player.global_position)
		if gap < near:
			near = gap
			_place = place
			_place_words.text = place


func _say_view() -> void:
	_words_left = WORDS_TIME
	var far := "%.2f m" % view.slow_distance
	if view.fast_distance != view.slow_distance:
		far = "%.2f m piano, %.2f m in corsa" % [view.slow_distance, view.fast_distance]
	_words.text = (
		"Telecamera %d di %d: %s, %s, Wren al %d%% della larghezza\n"
		% [_view_index + 1, views.size(), view.label, far, roundi(view.slow_place * 100.0)]
	)
	_words.text += "B cambia vista   Rotella vicino e lontano   K / L Wren al centro o a sinistra"
	_words.text += "   N luogo dopo\n"
	_words.text += (
		"Luce: %s   H cambia luce   J ferma e fa scorrere le ore   Y marea: %s, mare a %.2f m"
		% [LIGHTS[current_preset], "accesa" if tide.active else "spenta", _sea.level]
	)


## The sea, its bed and beach of sand, and wet feet for all that stands in it.
func _fill_sea() -> void:
	var beach := HarbourSand.new()
	beach.name = "Sand"
	beach.sea = _sea
	add_child(beach)
	var sand := beach.material
	var drawn_beach := get_node_or_null("Drawn_sabbia") as MeshInstance3D
	if drawn_beach != null:
		drawn_beach.material_override = sand
	for shore: HarbourShore in find_children("*", "HarbourShore", false, false):
		beach.take_gravel(shore.sand())
		shore.wear_sand(sand)
	_sea.level = float(data["mare"])
	_sea.build(sand, WORLD_LAYER)
	_sea.tell(sand)
	for drawn: MeshInstance3D in find_children("Drawn_*", "MeshInstance3D", false, false):
		_sea.tell(drawn.material_override)
	_sea.level_changed.connect(_keep_firm)
	tide = TideKeeper.new()
	tide.name = "Tide"
	add_child(tide)
	tide.set_up(_sea, current_preset)
	tide.active = with_tide or TIDE_WORD in OS.get_cmdline_user_args()
	_sea.alive = ALIVE_WORD in OS.get_cmdline_user_args()


func _surface(material: String) -> ShaderMaterial:
	var surface := ShaderMaterial.new()
	surface.shader = SURFACE
	surface.set_shader_parameter(&"tint", tints.get(material, Color.GRAY))
	return surface


## The ladders of the layout. One that a finished corner draws is only climbed here.
func _stand_ladders() -> void:
	var finished: Dictionary[String, bool] = {}
	for corner: FinishedCorner in find_children("*", "FinishedCorner", false, false):
		for title in corner.replaces:
			finished[title] = true
	for spec: Dictionary in data["scale_a_pioli"]:
		_stand_ladder(spec, not finished.has(spec.get("nome", "")))


## A ladder to climb, drawn in plain wood when it has to `wear` something.
func _stand_ladder(spec: Dictionary, wear := true) -> KitLadder:
	var ladder := KitLadder.new()
	ladder.foot = point_of(spec["piede"])
	ladder.top = point_of(spec["cima"])
	ladder.normal = Vector3(spec["verso"][0], 0.0, spec["verso"][1]).normalized()
	ladder.exit = point_of(spec["uscita"])
	add_child(ladder)
	ladder.add_to_group(KitLadder.GROUP)
	if not wear:
		return ladder
	var tall := ladder.top.y - ladder.foot.y
	var across := ladder.normal.cross(Vector3.UP)
	var wood := _surface("legno")
	for side in [-1.0, 1.0]:
		_draw_pole(
			ladder, Vector3(0.07, tall, 0.07), across * 0.25 * side + Vector3.UP * tall * 0.5, wood
		)
	for i in int(tall / RUNG_GAP):
		_draw_pole(ladder, Vector3(0.5, 0.05, 0.05), Vector3.UP * (i + 0.5) * RUNG_GAP, wood)
	return ladder


func _draw_pole(ladder: KitLadder, size: Vector3, at: Vector3, material: Material) -> void:
	var pole := BoxMesh.new()
	pole.size = size
	pole.material = material
	var drawn := MeshInstance3D.new()
	drawn.mesh = pole
	drawn.transform = Transform3D(Basis.looking_at(ladder.normal), ladder.foot + at)
	ladder.add_child(drawn)


## Going down a ladder she turns round, and the lens would stay over the deck she came from: it
## comes round behind her, where the hatch is open, and follows her through it.
func _look_down_the_hatch(delta: float) -> void:
	if player.state != Player.State.CLIMB:
		_hatch_time = 0.0
		return
	var starts := _hatch_time <= 0.0
	_hatch_time += delta
	if starts:
		_hatch_yaw = NAN
		for ladder: KitLadder in get_tree().get_nodes_in_group(KitLadder.GROUP):
			if ladder.top.distance_to(player.global_position) < HATCH_NEAR:
				_hatch_yaw = MovementMath.yaw_of(-ladder.normal)
	if is_nan(_hatch_yaw) or _hatch_time > HATCH_TURN * 3.0:
		return
	var turn := 1.0 - exp(-delta * 3.0 / HATCH_TURN)
	player.camera_rig.yaw = lerp_angle(player.camera_rig.yaw, _hatch_yaw, turn)


## The painted sky, and what the clock needs to light the place.
func _light() -> void:
	sun = $Sun
	_open_sky.visibility_changed.connect(_filter_shadows)
	environment = ($WorldEnvironment as WorldEnvironment).environment
	environment.sky = StorybookAtmosphere.make_sky()
	NearShade.take_over($WorldEnvironment as WorldEnvironment)
	lighting = StillmereLighting.load_file(lighting_path)
	($Sand as HarbourSand).lit_by(sun)


## Eight large places in the shadow map of the lamps, two squares each, instead of four large ones
## and many small. With more lamps than large places they took them from one another, and drew their
## shadows again even with nothing moving.
func _share_shadow_map() -> void:
	var screen := get_viewport()
	for quarter in SHADOW_QUARTERS:
		_shares_before.append(screen.get_positional_shadow_atlas_quadrant_subdiv(quarter))
		screen.set_positional_shadow_atlas_quadrant_subdiv(
			quarter, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4
		)


## Draws the pieces, one mesh for each material, and gives each its collision.
func _build() -> void:
	var tools: Dictionary[String, SurfaceTool] = {}
	var world := _add_body("Collisions", WORLD_LAYER)
	var steps := _add_body("Steps", STEP_LAYER)
	var finished: Dictionary[String, bool] = {}
	for corner: FinishedCorner in find_children("*", "FinishedCorner", false, false):
		for title in corner.replaces:
			finished[title] = true
	for room: LitRoom in find_children("*", "LitRoom", false, false):
		for title in room.replaces:
			finished[title] = true
	var gone: Dictionary[String, bool] = {}
	for shore: HarbourShore in find_children("*", "HarbourShore", false, false):
		for title in shore.replaces:
			finished[title] = true
		for title in shore.gives_ground_to:
			gone[title] = true
	for piece: Dictionary in data["pezzi"]:
		if gone.has(piece["nome"]):
			continue
		var faces := _faces_of(piece)
		var shape := CollisionShape3D.new()
		shape.name = piece["nome"]
		if piece.has("scatola"):
			var box := BoxShape3D.new()
			var bounds := _bounds_of(piece)
			box.size = bounds.size
			shape.shape = box
			shape.position = bounds.get_center()
		elif piece["concavo"]:
			var hollow := ConcavePolygonShape3D.new()
			hollow.set_faces(faces)
			shape.shape = hollow
		else:
			var hull := ConvexPolygonShape3D.new()
			hull.points = faces
			shape.shape = hull
		var body := steps if piece.has("gradino") else world
		body.add_child(shape, true)
		if finished.has(piece["nome"]) or not piece.has("materiale"):
			continue
		var material: String = piece["materiale"]
		if not tools.has(material):
			tools[material] = SurfaceTool.new()
			tools[material].begin(Mesh.PRIMITIVE_TRIANGLES)
			tools[material].set_smooth_group(-1)
		for at in faces:
			tools[material].add_vertex(at)
	for material: String in tools:
		tools[material].generate_normals()
		var drawn := MeshInstance3D.new()
		drawn.name = "Drawn_" + material
		drawn.mesh = tools[material].commit()
		drawn.material_override = _surface(material)
		add_child(drawn)


func _add_body(title: String, layer: int) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = title
	body.collision_layer = layer
	body.collision_mask = 0
	add_child(body)
	return body


static func _bounds_of(piece: Dictionary) -> AABB:
	var n: Array = piece["scatola"]
	var from := Vector3(n[0], n[1], n[2])
	return AABB(from, Vector3(n[3], n[4], n[5]) - from)


## The triangles of a piece, three corners each.
static func _faces_of(piece: Dictionary) -> PackedVector3Array:
	if piece.has("scatola"):
		var bounds := _bounds_of(piece)
		var box := BoxMesh.new()
		box.size = bounds.size
		return Transform3D(Basis.IDENTITY, bounds.get_center()) * box.get_faces()
	var faces := PackedVector3Array()
	var corners: Array = piece["vertici"]
	for i: int in piece["facce"]:
		faces.append(Vector3(corners[i * 3], corners[i * 3 + 1], corners[i * 3 + 2]))
	return faces
