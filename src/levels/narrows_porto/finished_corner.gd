## A corner of the harbour in its finished look: the model from Blender, its materials, and the
## collision of what the grey plan does not have.
## Built by tools/blender/narrows_porto/angolo_loggia.py.
class_name FinishedCorner
extends Node3D

## How the name of the mesh nobody sees begins: plain walls and roof that throw the shadow of all
## the stones.
const SHADOW := "Ombra"
## Render layer of what throws a shadow in the sun only, not in the soft lights of dusk.
const SUN_ONLY_LAYER := 1 << 10
## How the name of a mesh for far away begins; what follows is the name of the mesh it stands for.
const FAR := "Lontano_"
## The far mesh comes this much before the near one goes (m), so that there is never none.
## LevelBlend passes from one to the other over a moment, each dot of the screen to one of the two.
const FAR_OVERLAP := 0.1
## Where the light of a lantern starts to fade, and its shadow (m).
const FLAME_FADE := 70.0
const FLAME_SHADOW := 25.0
## The material of the panes of a lantern, whose glow follows the flames.
const PANE := "corno"
const MATERIALS := "res://assets/art/environments/narrows_porto/%s.tres"

## The model: its surfaces are named after the materials they wear.
@export var model: PackedScene
## The meshes that throw a shadow of their own; for all the others SHADOW does.
@export var casters: PackedStringArray = []
## Those of them that throw it in the sun only: a door standing open next to a lantern would draw
## a sharp shape on the paving.
@export var sun_only: PackedStringArray = []
## The pieces of the grey plan it takes the place of. They are not drawn, and stay solid.
@export var replaces: PackedStringArray = []
## Meshes of the model left out, because where it stands something else takes their place: a parapet
## that opens onto a ladder.
@export var leaves: PackedStringArray = []
## Round things it adds where Wren walks: the middle of the base, with the radius (m) in w.
@export var solids: PackedVector4Array = []
## How tall those are (m).
@export var solid_height := 0.9
## From how far (m) a mesh called FAR takes the place of the near one, by the name of the near one.
## Woven baskets and rows of slates get finer than a pixel, and shimmer at every step.
@export var far_from: Dictionary[String, float] = {}
## The far meshes are made of the same pieces with their edges square: they throw the shadow too,
## near and far, in place of the near ones. A plain body called SHADOW, `_` and the name of the
## near mesh does it instead where there is one.
@export var far_shadows := false
@export_group("Bounced light")
## The sun of the level: what it throws on the paving comes back up under the roof.
@export var sun: DirectionalLight3D
## Where the light comes back from.
@export var bounces: PackedVector3Array = []
@export var bounce_color := Color(1.0, 0.86, 0.68)
## The strength of a bounce for each unit of a sun straight overhead, and how far it reaches (m).
@export var bounce_energy := 0.9
@export var bounce_range := 8.0
## What comes in from the open sky with the paving in the shade of the building (part of a bounce).
@export_range(0.0, 1.0) var shade_share := 0.6
@export_group("Lanterns")
## The flames of the lanterns: they light up as the sun goes down.
@export var flames: PackedVector3Array = []
@export var flame_color := Color(1.0, 0.62, 0.3)
@export var flame_energy := 2.4
@export var flame_range := 7.5

## How much of them is lit by day because the weather is dark (HarbourWeather says it).
var gloom := 0.0

var _lamps: Array[OmniLight3D] = []
var _flames: Array[OmniLight3D] = []
var _panes: Array[ShaderMaterial] = []
var _time := 0.0


func _ready() -> void:
	var built := model.instantiate()
	add_child(built)
	for title in leaves:
		for prefix: String in ["", FAR, SHADOW + "_"]:
			var left_out := built.find_child(prefix + title, true, false)
			if left_out != null:
				left_out.free()
	for drawn: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		if drawn.name.begins_with(SHADOW):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			continue
		if not casters.has(drawn.name):
			drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if sun_only.has(drawn.name):
			drawn.layers = SUN_ONLY_LAYER
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			var material: Material = load(MATERIALS % worn)
			drawn.set_surface_override_material(i, material)
			if worn == PANE and not _panes.has(material):
				_panes.append(material)
	_split_by_distance(built)
	var body := StaticBody3D.new()
	body.name = "Solids"
	body.collision_mask = 0
	add_child(body)
	for solid in solids:
		var shape := CollisionShape3D.new()
		var round_shape := CylinderShape3D.new()
		round_shape.radius = solid.w
		round_shape.height = solid_height
		shape.shape = round_shape
		shape.position = Vector3(solid.x, solid.y + solid_height * 0.5, solid.z)
		body.add_child(shape)
	for at in bounces:
		var lamp := _add_lamp(at, bounce_color, bounce_range)
		lamp.omni_attenuation = 0.8
		lamp.light_specular = 0.0
		# A lit room has the light that comes back from the paving worked out already.
		lamp.light_cull_mask &= ~LitRoom.ROOM_LAYER
		_lamps.append(lamp)
	for at in flames:
		var flame := _add_lamp(at, flame_color, flame_range)
		# Without a shadow it would shine through the walls on the stairs behind them.
		flame.shadow_enabled = true
		flame.shadow_caster_mask &= ~SUN_ONLY_LAYER
		if not _is_in_a_room(at):
			flame.shadow_caster_mask &= ~(
				LitRoom.SHAPE_LAYER
				| LitRoom.NEAR_LAYER
				| LitRoom.NEAR_IN_SHADE_LAYER
				| LitRoom.SUN_LAYER
			)
		flame.distance_fade_enabled = true
		flame.distance_fade_begin = FLAME_FADE
		flame.distance_fade_shadow = FLAME_SHADOW
		_flames.append(flame)
	set_process(sun != null and not (_lamps.is_empty() and _flames.is_empty()))


func _process(delta: float) -> void:
	_time += delta
	var evening := dusk(sun.global_basis.z.y)
	_burn(maxf(evening, gloom))
	# By day their light is too weak to throw a shadow, and a shadow costs more than the light.
	# Told only when it changes: at every telling the engine draws the shadow again.
	for flame in _flames:
		if flame.shadow_enabled != (evening > 0.01):
			flame.shadow_enabled = evening > 0.01
	var toward := global_basis.inverse() * sun.global_basis.z
	var energy := bounce(toward, sun.light_energy, shade_share) * bounce_energy
	for lamp in _lamps:
		lamp.light_color = sun.light_color * bounce_color
		lamp.light_energy = energy
		lamp.visible = energy > 0.01


## The lamps of its lanterns.
func lanterns() -> Array[OmniLight3D]:
	return _flames


## How much the lanterns are lit with the sun at this height (sine of it): nobody lights them by
## day, all of them burn before it touches the sea.
static func dusk(height: float) -> float:
	return 1.0 - smoothstep(0.06, 0.24, height)


func _burn(share: float) -> void:
	for i in _flames.size():
		_flames[i].visible = share > 0.01
		_flames[i].light_energy = flame_energy * share * LampGlow.flicker(_time, i)
	for pane in _panes:
		pane.set_shader_parameter(&"lit", share * LampGlow.flicker(_time, 0))


func _add_lamp(at: Vector3, color: Color, reach: float) -> OmniLight3D:
	var lamp := OmniLight3D.new()
	lamp.position = at
	lamp.light_color = color
	lamp.omni_range = reach
	add_child(lamp)
	return lamp


## Whether a lantern shines inside a finished room: only there it draws the shape of the room, for
## the others the front of the house already stands in the way.
func _is_in_a_room(at: Vector3) -> bool:
	for room: LitRoom in get_parent().find_children("*", "LitRoom", false, false):
		if room.inside.has_point(room.transform.affine_inverse() * (transform * at)):
			return true
	return false


## Shows each mesh called FAR only from its distance on, and the near one only up to there.
func _split_by_distance(built: Node) -> void:
	for title in far_from:
		if leaves.has(title):
			continue
		var near := built.find_child(title, true, false) as GeometryInstance3D
		var far := built.find_child(FAR + title, true, false) as GeometryInstance3D
		near.visibility_range_end = far_from[title]
		if far_shadows and built.find_child(SHADOW + "_" + title, true, false) == null:
			var shadow := far.duplicate() as GeometryInstance3D
			shadow.name = SHADOW + "_" + title
			shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			far.add_sibling(shadow)
		far.visibility_range_begin = far_from[title] - FAR_OVERLAP
		LodBounds.share(built, [near, far])


## How much light the paving in front (+Z) gives back, with the light coming from `to_light`: all of
## it with the sun in front, `shade` of it with the sun behind the building.
static func bounce(to_light: Vector3, strength: float, shade: float) -> float:
	var lit := lerpf(shade, 1.0, smoothstep(-0.3, 0.3, to_light.z))
	return sqrt(maxf(to_light.y, 0.0)) * strength * lit
