class_name WaterRipple
extends Node3D
## One-shot expanding ring on a water surface that fades and frees itself.
##
## Spawn it under the player's feet when stepping in shallow water:
## [codeblock]
## WaterRipple.spawn(get_tree().current_scene, foot_position)
## [/codeblock]
## The ring shader ([code]vfx_water_ripple.gdshader[/code]) receives
## [code]progress[/code] and [code]fade[/code]; each ripple gets its own copy
## of the material so several can play at once.

## Scene spawned by [method spawn].
const SCENE_PATH := "res://src/vfx/water_ripple.tscn"

## Seconds from spawn until the ripple is gone.
@export var lifetime: float = 2.0
## Radius of the ring at the end of its life (m).
@export var end_radius: float = 0.9
## Opacity at spawn, 0..1.
@export_range(0.0, 1.0) var start_alpha: float = 0.8
## Exponent of the fade curve: >1 keeps the ring visible longer, then drops.
@export var fade_power: float = 1.5
## Height above the given position, to avoid z-fighting with the water (m).
@export var surface_offset: float = 0.02
## Mesh that draws the ring; its material is duplicated per ripple.
@export var ring_mesh: MeshInstance3D

var _age: float = 0.0
var _material: ShaderMaterial


func _ready() -> void:
	if ring_mesh == null:
		ring_mesh = get_node_or_null("Ring") as MeshInstance3D
	if ring_mesh != null:
		ring_mesh.scale = Vector3.ONE * end_radius
		var source := ring_mesh.get_active_material(0) as ShaderMaterial
		if source != null:
			_material = source.duplicate() as ShaderMaterial
			ring_mesh.material_override = _material
	_apply()


func _process(delta: float) -> void:
	advance(delta)


## Moves the ripple forward by [param delta] seconds; frees it when done.
func advance(delta: float) -> void:
	_age += delta
	_apply()
	if _age >= lifetime and not is_queued_for_deletion():
		queue_free()


## Normalised age, 0 at spawn and 1 at the end of [member lifetime].
func get_progress() -> float:
	if lifetime <= 0.0:
		return 1.0
	return clampf(_age / lifetime, 0.0, 1.0)


## Current opacity; reaches exactly 0 at the end of [member lifetime].
func get_alpha() -> float:
	return start_alpha * pow(1.0 - get_progress(), maxf(fade_power, 0.01))


## Instances a ripple under [param parent] at the global [param world_position].
static func spawn(parent: Node, world_position: Vector3) -> WaterRipple:
	var scene := load(SCENE_PATH) as PackedScene
	var ripple := scene.instantiate() as WaterRipple
	parent.add_child(ripple)
	ripple.global_position = world_position + Vector3.UP * ripple.surface_offset
	return ripple


func _apply() -> void:
	if _material == null:
		return
	# Ease-out so the ring starts fast and slows down, like a real ripple.
	var p := get_progress()
	_material.set_shader_parameter("progress", 1.0 - pow(1.0 - p, 2.0))
	_material.set_shader_parameter("fade", get_alpha())
