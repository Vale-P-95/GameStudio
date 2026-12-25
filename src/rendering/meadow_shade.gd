## Tufts, hollows and the shade between them for the meadow of a land. One field of heights around
## the viewer (MeadowShadeMap) gives the blades their height, turns their light toward the side of
## the tuft they stand on, and stops the sun along its ray. The light is moved, not taken away:
## measured against its mean a few metres around, it leaves the hollows violet and makes the tops
## golden. No shadow map, no extra draw call. Off unless asked: the land adds the node with `false`
## and nothing changes until `set_enabled(true)` or the `--meadow-shade` user argument.
class_name MeadowShade
extends Node

const ARGUMENT := "--meadow-shade"
const Code := preload("res://src/rendering/meadow_shade_code.gd")
const ShadeMap := preload("res://src/rendering/meadow_shade_map.gd")
## Height of the sun (sine) under which the shade fades away, and where it is whole.
const DUSK := Vector2(0.02, 0.10)
## Height of the sun (sine) between a raking light and a high one.
const RAKING := Vector2(0.35, 0.75)

## How much of the tufts, of the shade on the blades and of that on the ground is used (0-1).
@export var shape := 1.0
@export var blade_shade := 1.0
@export var ground_shade := 0.5
## How far the light turns with the side of a tuft, and how far its blades open outward.
@export var turn := 2.2
@export var splay := 0.6
## How much the blades of a tuft share one light (0-1).
@export var together := 0.8
## Light given back to the whole meadow, so that its mean stays what it was, and violet in the
## deepest hollows: under a raking sun (x) and a high one (y).
@export var level := Vector2(1.19, 1.14)
@export var violet := Vector2(0.24, 0.10)

var map: ShadeMap
## Milliseconds it took to switch on, for the measures.
var build_ms := 0

var _start_on := false
var _world: StillmereWorld
var _shaders: Dictionary[ShaderMaterial, Shader] = {}
var _dusk := -1.0
var _high := -1.0


func _init(on := false) -> void:
	name = "MeadowShade"
	_start_on = on


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	set_process(false)
	if _start_on or ARGUMENT in OS.get_cmdline_user_args():
		# The land is still being built: the grass comes after this node.
		if not _world.is_node_ready():
			await _world.ready
		set_enabled(true)


## True while the field is in use.
func is_enabled() -> bool:
	return map != null


## Switches the technique on or off at run time. Returns false, leaving the land as it was, when
## there is no compute or a shader has changed.
func set_enabled(on: bool) -> bool:
	if on == is_enabled():
		return true
	if not on:
		_switch_off()
		return true
	var ground := _world.terrain.material
	if ground.shader_override == null or RenderingServer.get_rendering_device() == null:
		return false
	var blades := grass_materials(_world.ground.grass)
	if blades.is_empty() or not Code.fits_ground(ground.shader_override.code):
		push_warning("MeadowShade: a shader changed, the meadow stays as it was")
		return false
	var started := Time.get_ticks_msec()
	map = ShadeMap.new()
	map.name = "Map"
	add_child(map)
	var side := int(_world.layout.terrain_size())
	map.setup(
		stitched(_world.terrain.data, Terrain3DRegion.TYPE_HEIGHT, side),
		stitched(_world.terrain.data, Terrain3DRegion.TYPE_CONTROL, side),
		_world.ground.grass[-1].clump_image(side),
		patch_values(_world.ground.patches())
	)
	_shaders = dress(blades)
	for material in blades:
		HorizonShadows.adopt(_world, material.shader)
	for material in blades:
		map.register(material.set_shader_parameter)
	ground.shader_override.code = Code.ground(ground.shader_override.code)
	map.register(ground.set_shader_param)
	publish()
	build_ms = Time.get_ticks_msec() - started
	set_process(true)
	return true


## Hands the exported values to the materials: call it after changing one.
func publish() -> void:
	_dusk = -1.0
	map.publish("ms_shape", shape)
	map.publish("ms_turn", turn * shape)
	map.publish("ms_splay", splay * shape)
	map.publish("ms_together", together * shape)


## The materials of the rings that hold blades, not litter.
static func grass_materials(rings: Array[GrassRing]) -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	for ring in rings:
		for material in ring.materials():
			if Code.fits_grass(material.shader.code):
				out.append(material)
	return out


## Gives the materials the shader that reads the field, one for all, and returns the shader each
## had before. The parameters stay.
static func dress(materials: Array[ShaderMaterial]) -> Dictionary[ShaderMaterial, Shader]:
	var before: Dictionary[ShaderMaterial, Shader] = {}
	var made: Dictionary[Shader, Shader] = {}
	for material in materials:
		before[material] = material.shader
		if not made.has(material.shader):
			made[material.shader] = Shader.new()
			made[material.shader].code = Code.grass(
				HorizonShadowCode.unpatched(material.shader.code)
			)
		change_shader(material, made[material.shader])
	return before


static func change_shader(material: ShaderMaterial, shader: Shader) -> void:
	var kept := {}
	for uniform: Dictionary in material.shader.get_shader_uniform_list():
		kept[uniform["name"]] = material.get_shader_parameter(uniform["name"])
	material.shader = shader
	for key: String in kept:
		if kept[key] != null:
			material.set_shader_parameter(key, kept[key])


## What the field needs of the colour patches of the land: where they lay the earth bare.
static func patch_values(patches: Dictionary) -> Dictionary:
	return {
		"patch_noise": GroundPatches.noise_texture().get_image(),
		"patch_metres": float(patches.get("metres", 70.0)),
		"bare_strength": float(patches.get("bare", 0.0)),
	}


## One map (heights or paint) of a square land centred on the origin, a texel per metre.
static func stitched(data: Terrain3DData, type: int, side: int) -> Image:
	var whole := Image.create_empty(side, side, false, Image.FORMAT_RF)
	for at: Vector2i in data.get_region_locations():
		var region := data.get_region(at)
		var piece: Image = region.get_map(type)
		var to := at * region.region_size + Vector2i.ONE * (side / 2)
		whole.blit_rect(piece, Rect2i(Vector2i.ZERO, piece.get_size()), to)
	return whole


func _switch_off() -> void:
	set_process(false)
	remove_child(map)  # gives the parameters back before the shaders change
	map.queue_free()
	map = null
	for material in _shaders:
		change_shader(material, _shaders[material])
		HorizonShadows.adopt(_world, material.shader)
	_shaders.clear()
	var ground := _world.terrain.material
	ground.shader_override.code = Code.without_ground(ground.shader_override.code)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var to_sun := _world.sun.global_basis.z.normalized()
	map.follow(camera.global_position, to_sun)
	var dusk := smoothstep(DUSK.x, DUSK.y, to_sun.y)
	var high := snappedf(smoothstep(RAKING.x, RAKING.y, to_sun.y), 0.01)
	if not is_equal_approx(dusk, _dusk) or not is_equal_approx(high, _high):
		_dusk = dusk
		_high = high
		map.publish("ms_level", lerpf(1.0, lerpf(level.x, level.y, high), dusk))
		map.publish("ms_violet", lerpf(violet.x, violet.y, high))
		map.publish("ms_blade_shade", blade_shade * dusk)
		map.publish("ms_ground_shade", ground_shade * dusk)
