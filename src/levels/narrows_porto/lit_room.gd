## A room of the harbour in its finished look, lit by the sky and the sun of the hour that come in
## from its openings and by its fire. The bounced light is worked out beforehand in layers
## (tools/blender/narrows_porto/cuoci_luce.py); here each layer gets the colour and the strength its
## light has now, so the room follows the clock and the flames without lamps that do not exist.
class_name LitRoom
extends Node3D

## The light of the room fades into that of the quay in the thickness of its walls and floor (m).
const AIR_EDGE := 0.35
## As many openings as the shader of the room looks at.
const OPENINGS := 6
## What the room is drawn on, so that the lamps that stand for bounced light can leave it out.
const ROOM_LAYER := 1 << 6
## What throws the shadows of the room: only what shines inside it has to draw it. For the lights
## outside, the front and the roof of the house already stand in the way.
const SHAPE_LAYER := 1 << 11
## Who comes into the room and throws a shadow by its fire: the harbour around is left out.
const GUEST_LAYER := 1 << 12
## The shape of the room the eye is in or near: there the sun and the open sky draw it too, or they
## would reach a lamp or Wren through its walls. Of the other rooms nobody sees the difference.
const NEAR_LAYER := 1 << 13
## In place of NEAR_LAYER when the room stands in the shade of the cliff: the sun leaves it out.
const NEAR_IN_SHADE_LAYER := 1 << 17
## How near (m).
const NEAR := 10.0
## The same for the sun, which is seen on the floor through the openings from farther: past this (m)
## the front and the roof of the house throw the only shadows left to see. Before, the sun drew the
## shapes of all the rooms at every frame, from anywhere in the harbour.
const SUN_LAYER := 1 << 15
const SUN_NEAR := 25.0
## Past SUN_NEAR a room is a few dark panes: its meshes step down to their lighter levels sooner.
const FAR_DETAIL := 0.25
## Higher than this over the floor, water has run off (m).
const WET_FLOOR := 0.18
const TEXTURES := "res://assets/art/environments/narrows_porto/%s_%s.webp"
const SURFACE := preload("res://src/levels/narrows_porto/room_surface.gdshader")
const CLOTH := preload("res://src/levels/narrows_porto/room_cloth.gdshader")
const PHOTO := preload("res://src/levels/narrows_porto/room_photo.gdshader")
## Surfaces of the real room that get their material in one frame, when it takes the place of its
## pictures.
const DRESSED_AT_ONCE := 4
## After a jump the screen stays covered until the room is real, if Wren lands nearer than this (m):
## then the camera behind her is always near enough for RoomSwap to read it.
const LANDS_NEAR := 12.0
## Hour of each layer of the sun, the same as ORE_SOLE of cuoci_luce.py.
const SUN_HOURS: Array[float] = [9.8, 10.9, 12.0, 13.0, 14.1, 15.2]
## The first and last hours the sun looks into the openings, which face south.
const SUN_ENTERS := Vector2(8.8, 16.2)
## What is left, well inside, of the colour the sun gives Wren in full shade: see _shelter_wren().
const SHELTER := 0.12
## The same at night, when that colour is the grey of the moon and without it her hair goes black.
const SHELTER_AT_NIGHT := 0.5
## What the room keeps of the lamp of the fire, that must not grow with `direct`.
const DIRECT_AT_DUSK := 0.9
## What is left on the room of the light of the fire at noon, for an eye used to the day.
const FIRE_AT_NOON := 0.4

## The model, by its path: named as a resource it would be in memory from anywhere in the harbour.
@export_file("*.glb") var model := ""
## The bounced light: sky, fire, then one layer for each of SUN_HOURS.
@export_file("*.hdr") var layers := ""
## The pictures that stand for the room from afar; without them it is always the real one.
@export var photo: RoomPhoto
## How each material looks, by its name, or by "mesh/material" for one mesh alone.
@export var looks: Dictionary[String, RoomLook] = {}
## The pieces of the grey plan it takes the place of; they stay solid.
@export var replaces: PackedStringArray = []
## What throws the shadows in the sun and by the fire: the same shapes with a quarter of the
## triangles, which nobody sees. The fire draws them again at every frame.
@export var shadow: PackedScene
@export var sun: DirectionalLight3D
@export var clock: DayNightCycle
@export var fire: RoomFire
## Tells when the sun does not reach the room anyway.
@export var shade: SunShade
@export_group("Openings")
## Middle of each opening on the wall of the sea, and half its width and height (m).
@export var opening_at: PackedVector3Array = []
@export var opening_half: PackedVector2Array = []
@export_group("Light")
## How bright the sky seen from the openings is for each unit of ambient light of the hour.
@export var sky_strength := 17.0
## How much of its blue the sky keeps once it is in: the eye takes most of it for white.
@export_range(0.0, 1.0) var sky_colour := 0.45
## A room is a hundred times darker than the quay in the sun. The eye opens on the walls and closes
## on the window at the same time, a picture cannot: what bounces is raised by these, and what
## shines straight in is set by `direct`, so that both stay readable together.
## What is left of the sky when the sun is on the horizon: outside the clock keeps it bright to
## play by, in here the fire has to win.
@export_range(0.0, 1.0) var sky_at_dusk := 0.3
@export var sun_strength := 12.0
@export var fire_strength := 4.0
@export var direct := 2.6
## How much of the sun the sea throws up on the vaults, for a room open on the water.
@export var sea_glints := 0.0
## How much water lies on its floor, for a room that is washed all day.
@export_range(0.0, 1.0) var wet := 0.0
## What of the sky, of the fire and of the sun reaches somebody in the middle of the room, on the
## average of its walls: the light of the layers is for the room alone, Wren gets hers from this.
@export var share_of_sky := Vector3(0.040, 0.035, 0.031)
@export var share_of_fire := Vector3(0.019, 0.014, 0.0098)
@export var share_of_sun := Vector3(0.010, 0.0074, 0.0046)
@export_group("Eye")
## Inside this box (its own space) the eye gets used to the dark of the room.
@export var inside := AABB()
## How much the eye opens in the room, and how long it takes to (s).
@export var eye_opens := 1.35
## The same by the light of the fire alone.
@export var eye_opens_dark := 1.7
## Strength of the sky (its layer) that counts as full day.
@export var full_day := 5.0
@export var eye_seconds := 0.9
@export var picture: WorldEnvironment

## Far rooms drawn lightly, in the picture and in the shadow of the sun; off only to compare.
var lightened := true

var _eye := 1.0
var _air: ReflectionProbe
## Brightness of the air when the mirror of the room was drawn: see _fill_air().
var _air_drawn := -1.0
var _lights: Dictionary[StringName, Vector3] = {}
var _wren: Node3D
## How much of the shade of the open air Wren still carries: 1 outside, SHELTER well inside.
var _outdoors := 1.0
## 0 with the shutters of the night, 1 at noon.
var _day := 1.0
var _materials: Array[ShaderMaterial] = []
## What throws the shadows of the room, and the room it takes in the world.
var _shapes: Array[MeshInstance3D] = []
var _boxes: Array[AABB] = []
## The place of each shape among the things `shade` knows one by one.
var _places: PackedInt32Array = []
## For which eye and which shade their layers were chosen last.
var _chosen := Vector2i.ONE * -1
## In full only with the eye near: four rooms of them took 350 MB of video memory all the time.
var _textures := NearTextures.new()
## Only for a room with a RoomPhoto.
var _swap: RoomSwap
var _far: ShaderMaterial
var _pictures: Array[MeshInstance3D] = []
## The real room, or null with the eye far; out of the tree until it is all dressed.
var _built: Node
var _drawn: Array[MeshInstance3D] = []
var _light: TextureLayered
var _made: Dictionary[String, ShaderMaterial] = {}
## Mesh and surface of those still without their material.
var _undressed: Array[Array] = []


func _ready() -> void:
	var far_too := photo != null and shadow != null
	if far_too:
		_swap = RoomSwap.new()
		_swap.model_path = model
		_swap.layers_path = layers
		_swap.box = global_transform * inside
		_swap.came.connect(_bring)
		_swap.left.connect(_let_go)
		_swap.hurried.connect(_finish)
		add_to_group(PaintWarmup.COMING)
		add_child(_swap)
	_textures.box = global_transform * inside
	add_child(_textures)
	if not far_too:
		_bring(load(model), load(layers))
		_finish()
	if shadow != null:
		var thrown := shadow.instantiate()
		add_child(thrown)
		for plain: MeshInstance3D in thrown.find_children("*", "MeshInstance3D", true, false):
			plain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			plain.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if plain.get_child_count() > 0:
				# It is here for the occlusion culling alone: its pieces throw the shadow.
				plain.layers = 0
				continue
			plain.layers = SHAPE_LAYER | NEAR_LAYER
			_shapes.append(plain)
			_boxes.append(plain.global_transform * plain.get_aabb())
			if far_too:
				_stand_in(plain)
	_air = ReflectionProbe.new()
	_air.position = inside.get_center()
	_air.size = inside.grow(AIR_EDGE).size
	_air.interior = true
	_air.blend_distance = AIR_EDGE
	_air.max_distance = 12.0
	_air.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	add_child(_air)
	if picture != null and picture.camera_attributes == null:
		picture.camera_attributes = CameraAttributesPractical.new()
	_process(0.0)


func _exit_tree() -> void:
	if _built != null and not _built.is_inside_tree():
		_drawn.clear()
		_built.free()
		_built = null


## Brings and dresses the real room at once (RoomSwap calls it when there is no time to wait).
func _finish() -> void:
	if not is_real():
		_dress(_undressed.size())


func _process(delta: float) -> void:
	if _built != null and not _built.is_inside_tree():
		_dress(DRESSED_AT_ONCE)
	var environment := picture.environment if picture != null else null
	if environment != null:
		var sky := sky_light(environment)
		if sun != null:
			sky *= lerpf(sky_at_dusk, 1.0, smoothstep(0.0, 0.4, sun.global_basis.z.y))
		var grey := Vector3.ONE * sky.dot(Vector3(0.2126, 0.7152, 0.0722))
		_day = clampf(grey.x * sky_strength / full_day, 0.0, 1.0)
		_tell(&"room_sky", grey.lerp(sky, sky_colour) * sky_strength)
	if sun != null:
		var hour := clock.time_of_day if clock != null else 12.5
		_tell(&"room_hour", layers_of(hour))
		var light := sun.light_color.srgb_to_linear() * sun.light_energy
		var high := smoothstep(0.2, 0.5, sun.global_basis.z.y)
		_tell(&"direct", lerpf(DIRECT_AT_DUSK, direct, high * enters(hour)))
		# Over the sea and high, it can only come in by an opening: the walls let nothing through.
		_tell(&"sun_way", sun.global_basis.z if high > 0.0 else Vector3.ZERO)
		_tell(&"room_sun", _vector(light) * sun_strength * enters(hour))
		# From behind the front it could only come in by the cracks of the corners.
		sun.shadow_caster_mask &= ~SHAPE_LAYER
		if sun.global_basis.z.z > 0.0:
			sun.light_cull_mask |= ROOM_LAYER
			sun.shadow_caster_mask |= SUN_LAYER
		else:
			sun.light_cull_mask &= ~ROOM_LAYER
			sun.shadow_caster_mask &= ~SUN_LAYER
	if fire != null:
		fire.share = lerpf(1.0, FIRE_AT_NOON, _day)
		_tell(&"room_fire", fire.glow() * fire_strength)
		_tell(&"room_heart", fire.heart())
		fire.eye = _eye
	_show_shape()
	_fill_air()
	_shade_wren()
	_shelter_wren()
	_open_eye(delta)


## Which two layers of the sun stand around `hour`, and how far it is from the first to the second.
static func layers_of(hour: float) -> Vector3:
	var last := SUN_HOURS.size() - 1
	for i in last:
		if hour < SUN_HOURS[i + 1]:
			var share := inverse_lerp(SUN_HOURS[i], SUN_HOURS[i + 1], hour)
			return Vector3(i, i + 1, clampf(share, 0.0, 1.0))
	return Vector3(last, last, 0.0)


## How much of the sun still finds the openings at `hour`: it goes round the corner of the house.
static func enters(hour: float) -> float:
	var morning := smoothstep(SUN_ENTERS.x, SUN_HOURS[0], hour)
	return morning * (1.0 - smoothstep(SUN_HOURS[-1], SUN_ENTERS.y, hour))


## The colour and strength of the open sky over the horizon, as the openings see it.
static func sky_light(environment: Environment) -> Vector3:
	return (
		_vector(environment.ambient_light_color.srgb_to_linear()) * environment.ambient_light_energy
	)


static func _vector(color: Color) -> Vector3:
	return Vector3(color.r, color.g, color.b)


func _tell(what: StringName, value: Variant) -> void:
	if value is Vector3:
		_lights[what] = value
	if _built != null:
		for material in _materials:
			material.set_shader_parameter(what, value)
	if _far != null:
		_far.set_shader_parameter(what, value)


func _show_shape() -> void:
	var camera := get_viewport().get_camera_3d()
	var far := 0.0
	if camera != null:
		far = distance_to(inside, global_transform.affine_inverse() * camera.global_position)
	var layers_here := layers_seen_from(far)
	if not lightened:
		layers_here |= SUN_LAYER
	var choice := Vector2i(layers_here, shade.turns if shade != null else 0)
	if choice == _chosen:
		return
	_chosen = choice
	if shade != null and _places.is_empty():
		for i in _shapes.size():
			_places.append(shade.place_of(_shapes[i], _boxes[i]))
	for i in _shapes.size():
		var shaded := shade != null and (shade.is_hidden(_places[i]) or shade.is_shaded(_boxes[i]))
		_shapes[i].layers = layers_in_shade(layers_here) if shaded else layers_here
	for drawn in _drawn:
		drawn.lod_bias = 1.0 if layers_here & SUN_LAYER else FAR_DETAIL


## The same once the shape stands in the shade of the cliff: the sun leaves it out.
static func layers_in_shade(seen: int) -> int:
	var others := seen & ~(SUN_LAYER | NEAR_LAYER)
	return others | (NEAR_IN_SHADE_LAYER if seen & NEAR_LAYER else 0)


## The layers of the shapes for an eye this `far` (m) from the room.
static func layers_seen_from(far: float) -> int:
	return SHAPE_LAYER | (NEAR_LAYER if far < NEAR else 0) | (SUN_LAYER if far < SUN_NEAR else 0)


## How far `at` is from `room`, along the axis it is farthest (m).
static func distance_to(room: AABB, at: Vector3) -> float:
	var out := (room.position - at).max(at - room.end)
	return maxf(0.0, out[out.max_axis_index()])


## The light that fills the room for all that is not part of it: Wren, her weapons, what she drops.
## It takes the place of the open sky, whose blue has no business in here at night.
func _fill_air() -> void:
	var air: Vector3 = _lights.get(&"room_sky", Vector3.ZERO) * share_of_sky
	air += _lights.get(&"room_fire", Vector3.ZERO) * share_of_fire
	air += _lights.get(&"room_sun", Vector3.ZERO) * share_of_sun
	var most := maxf(air[air.max_axis_index()], 0.0001)
	_air.ambient_color = Color(air.x / most, air.y / most, air.z / most).linear_to_srgb()
	_air.ambient_color_energy = most
	# The mirror is drawn once; by night it is dimmed like the room.
	if _air_drawn < 0.0:
		_air_drawn = most
	_air.intensity = clampf(most / _air_drawn, 0.0, 4.0)


## Where Wren stands and leans, for the soft shade under and beside her: no lamp throws it, she
## stands in the way of the light of the walls.
func _shade_wren() -> void:
	if not is_instance_valid(_wren):
		_wren = get_tree().get_first_node_in_group(&"player") as Node3D
		if _wren != null:
			_lighten_shadow()
	var at := Vector3(0.0, -1000.0, 0.0)
	if _wren != null and _wren.is_visible_in_tree():
		at = _wren.global_position
	_tell(&"wren_at", at)


## Lanterns draw her shadow again at every breath, six times over: in the open too her simple shape
## is enough.
func _lighten_shadow() -> void:
	for part: MeshInstance3D in _wren.find_children("*", "MeshInstance3D", true, false):
		if part.name != PlainShadow.TWIN:
			PlainShadow.give(part, GUEST_LAYER)


## In the open the paint of Wren keeps the colour of the sun even in full shade (wren_light): under
## a roof that would light her orange at dusk with a sun that does not reach her.
func _shelter_wren() -> void:
	var outdoors := 1.0
	if _wren != null:
		var at := global_transform.affine_inverse() * _wren.global_position + Vector3.UP
		var hour := clock.time_of_day if clock != null else 12.5
		outdoors = outdoors_at(inside, at, shelter_at(hour))
	if absf(outdoors - _outdoors) < 0.02 and (outdoors != 1.0 or _outdoors == 1.0):
		return
	_outdoors = outdoors
	for part: MeshInstance3D in _wren.find_children("*", "MeshInstance3D", true, false):
		if part.name != PlainShadow.TWIN:
			PlainShadow.give(part, GUEST_LAYER)
		for i in part.get_surface_override_material_count():
			_dim_shade(part.get_active_material(i) as ShaderMaterial, outdoors)
		_dim_shade(part.material_override as ShaderMaterial, outdoors)


## What is left of the open air well inside at `hour`: the moon has not the colour of the sunset.
static func shelter_at(hour: float) -> float:
	var night := maxf(smoothstep(19.0, 20.5, hour), 1.0 - smoothstep(4.5, 6.0, hour))
	return lerpf(SHELTER, SHELTER_AT_NIGHT, night)


## 1 outside `room`, `least` a metre and more inside it.
static func outdoors_at(room: AABB, at: Vector3, least := SHELTER) -> float:
	var low := at - room.position
	var high := room.end - at
	var deep := minf(minf(low.x, high.x), minf(low.z, high.z))
	if low.y < 0.0 or high.y < 0.0:
		deep = 0.0
	return lerpf(1.0, least, smoothstep(0.0, 1.0, deep))


static func _dim_shade(material: ShaderMaterial, share: float) -> void:
	if material == null or material.shader == null:
		return
	for what: StringName in [&"shade_tint", &"hair_shade_tint"]:
		var kept := StringName("outdoor_%s" % what)
		if not material.has_meta(kept):
			var now: Variant = material.get_shader_parameter(what)
			if now == null:
				now = RenderingServer.shader_get_parameter_default(material.shader.get_rid(), what)
			if now == null:
				continue
			material.set_meta(kept, now)
		var full: Variant = material.get_meta(kept)
		var color: Color = full if full is Color else Color(full.x, full.y, full.z)
		var dim := color.srgb_to_linear() * share
		material.set_shader_parameter(what, Color(dim.r, dim.g, dim.b).linear_to_srgb())


func _open_eye(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or picture == null:
		return
	var here := inside.has_point(global_transform.affine_inverse() * camera.global_position)
	var wanted := lerpf(eye_opens_dark, eye_opens, sqrt(_day)) if here else 1.0
	if not here and absf(_eye - 1.0) < 0.002:
		# Another room may have the eye now.
		return
	_eye = wanted if delta == 0.0 else lerpf(_eye, wanted, 1.0 - exp(-delta * 3.0 / eye_seconds))
	picture.camera_attributes.exposure_multiplier = _eye


func _wear(worn: String) -> ShaderMaterial:
	var look: RoomLook = looks.get(worn, RoomLook.new())
	var material := ShaderMaterial.new()
	material.shader = CLOTH if look.cloth else SURFACE
	material.resource_name = worn
	if not look.texture.is_empty():
		_textures.wear(material, &"albedo_map", TEXTURES % [look.texture, "colore"])
		_textures.wear(material, &"normal_map", TEXTURES % [look.texture, "normali"])
		if ResourceLoader.exists(TEXTURES % [look.texture, "orm"]):
			_textures.wear(material, &"orm_map", TEXTURES % [look.texture, "orm"])
	material.set_shader_parameter(&"repeats", look.repeats)
	material.set_shader_parameter(&"turned", look.turned)
	material.set_shader_parameter(&"gain", look.gain)
	material.set_shader_parameter(&"fine", look.fine)
	material.set_shader_parameter(&"painted", look.painted)
	material.set_shader_parameter(&"direct", direct)
	material.set_shader_parameter(&"normal_depth", look.normal_depth)
	material.set_shader_parameter(&"roughness", look.roughness)
	material.set_shader_parameter(&"metallic", look.metallic)
	material.set_shader_parameter(&"through", look.through)
	material.set_shader_parameter(&"flow", look.flow)
	material.set_shader_parameter(&"sea_glints", sea_glints)
	material.set_shader_parameter(&"wet", wet)
	material.set_shader_parameter(&"wet_below", to_global(inside.position).y + WET_FLOOR)
	_tell_openings(material)
	_materials.append(material)
	return material


func _tell_openings(material: ShaderMaterial) -> void:
	var middles := PackedVector3Array()
	for at in opening_at:
		middles.append(global_transform * at)
	var halves := opening_half.duplicate()
	while middles.size() < OPENINGS:  # the shader always looks at all of them: far and shut
		middles.append(Vector3(0.0, -500.0, middles[0].z if not middles.is_empty() else 0.0))
		halves.append(Vector2(0.01, 0.01))
	material.set_shader_parameter(&"opening_at", middles)
	material.set_shader_parameter(&"opening_half", halves)


## Whether the real room is the one that is drawn.
func is_real() -> bool:
	return _built != null and _built.is_inside_tree()


## Whether Wren is so near that the pictures must not be seen, and the real room is not there yet.
func is_missing() -> bool:
	if _swap == null or is_real() or not _swap.can_process() or not _swap.is_processing():
		return false
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	return wren != null and NearTextures.distance_to(_swap.box, wren.global_position) < LANDS_NEAR


## The real room is read: it gets dressed a few surfaces at a time, out of sight.
func _bring(read: PackedScene, light: TextureLayered) -> void:
	_built = read.instantiate()
	_undressed.clear()
	_drawn.clear()
	_chosen = Vector2i.ONE * -1
	for drawn: MeshInstance3D in _built.find_children("*", "MeshInstance3D", true, false):
		drawn.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		drawn.layers = ROOM_LAYER
		_drawn.append(drawn)
		drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in drawn.mesh.get_surface_count():
			_undressed.append([drawn, i])
	_light = light
	for material in _materials:
		material.set_shader_parameter(&"layers", light)


## Dresses at most `most` surfaces; after the last one the room takes the place of its pictures.
func _dress(most: int) -> void:
	for turn in mini(most, _undressed.size()):
		var next: Array = _undressed.pop_back()
		var drawn: MeshInstance3D = next[0]
		var worn := drawn.mesh.surface_get_material(next[1]).resource_name
		if looks.has("%s/%s" % [drawn.name, worn]):
			worn = "%s/%s" % [drawn.name, worn]
		if not _made.has(worn):
			_made[worn] = _wear(worn)
			_made[worn].set_shader_parameter(&"layers", _light)
		drawn.set_surface_override_material(next[1], _made[worn])
	if _undressed.is_empty():
		add_child(_built)
		for picture_of in _pictures:
			picture_of.visible = false


## The pictures take the place of the room, and its model, its light and all it wears, the small
## textures too, leave the memory.
func _let_go() -> void:
	for picture_of in _pictures:
		picture_of.visible = true
	_undressed.clear()
	_drawn.clear()
	_built.free()
	_built = null
	_light = null
	_made.clear()
	_materials.clear()
	_textures.forget()


## The pictures of the room laid on `shape`, one of those that throw its shadows.
func _stand_in(shape: MeshInstance3D) -> void:
	if _far == null:
		_far = ShaderMaterial.new()
		_far.shader = PHOTO
		_far.set_shader_parameter(&"paint_map", load(photo.paint))
		_far.set_shader_parameter(&"light_map", load(photo.light))
		var lenses := PackedVector3Array()
		for from in photo.fronts:
			lenses.append(photo.lens(from))
		_far.set_shader_parameter(&"fronts", global_transform * photo.fronts)
		_far.set_shader_parameter(&"front_lenses", lenses)
		_far.set_shader_parameter(&"front_count", photo.fronts.size())
		_far.set_shader_parameter(&"far", photo.far)
		_far.set_shader_parameter(&"eye_count", photo.eyes.size())
		_far.set_shader_parameter(&"eyes", global_transform * photo.eyes)
		_far.set_shader_parameter(&"direct", direct)
		_tell_openings(_far)
		for i in range(0, photo.floors.size(), 2):
			var boards := PlaneMesh.new()
			var across := (photo.floors[i + 1] - photo.floors[i]).abs()
			boards.size = Vector2(across.x, across.z)
			var middle := (photo.floors[i] + photo.floors[i + 1]) * 0.5
			_lay(boards, global_transform * Transform3D(Basis.IDENTITY, middle))
	_lay(shape.mesh, shape.global_transform)


func _lay(mesh: Mesh, where: Transform3D) -> void:
	var seen := MeshInstance3D.new()
	seen.mesh = mesh
	seen.material_override = _far
	seen.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	seen.layers = ROOM_LAYER
	seen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(seen)
	seen.global_transform = where
	_pictures.append(seen)
