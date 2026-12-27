# PROTOTYPE - NOT FOR PRODUCTION
## Puts Minuteria on the real Hollow Plains and keeps it under the eye. Once the land is loaded:
##     MinuteriaPiane.stendi(world, camera.global_position)
##     MinuteriaPiane.accendi(world, false)
## or as the hook of a picture runner: `apply(world, camera)`. From then on it follows the camera of
## the viewport: when the eye leaves the middle, another window of land is filled a little a frame
## and put in place of the first in one.
## The things lie on the height that is drawn (DrawnGround when GroundRelief is on), take the colour of
## the ground under them and the light of the storybook shaders, and use the depth pyramid of the
## game (FarDepth): the one already on the compositor, or a new one that leaves with this node.
class_name MinuteriaPiane
extends Node

const NOME := ^"MinuteriaPiane"
## A new window is begun when the eye is this far from the middle of the one in use (m), and it is
## put this far ahead of a running eye: about where she will be when it is ready.
const SPOSTA := 3.0
const ANTICIPO_S := 1.1
const ANTICIPO_M := 9.0
const PASSO := 8.0
const SOTTO := "	ROUGHNESS = roughness;"
const TESTA := "varying vec3 v_vertex;"
const LUCE := "+ 0.28, 0.0, 1.0) * ATTENUATION;"
const LUCE_NOSTRA := "+ 0.28, 0.0, 1.0) * min(ATTENUATION, small_sun);"
## The little sky that a stone leaves to the earth around it, and its shadow.
const OMBRA_TESTA := """#include "res://minuteria/gioco/ombra_piane.gdshaderinc"
varying float small_sun;
"""
const OMBRA := """	// The cameras that take the colour of the ground from above are flat: they must not see this.
	vec2 small_light = PROJECTION_MATRIX[3][3] > 0.5 ? vec2(1.0) : small_light_at(v_vertex.xz);
	ALBEDO *= mix(vec3(0.52, 0.45, 0.46), vec3(1.0), small_light.x);
	small_sun = small_light.y;
"""

var minuteria: Minuteria
var terreno: TerrenoVero
## Follows the camera. Off: only `stendi` moves the window.
var segue := true
## Windows changed while playing.
var scambi := 0

var _world: Node3D
var _air: WorldEnvironment
var _depth: FarDepth
var _mine := false
var _windows: Array[FinestraMinuta] = []
var _last_eye := Vector3.INF
var _speed := Vector2.ZERO


static func apply(world: Node3D, camera: Camera3D) -> void:
	stendi(world, camera.global_position)


## Shows or hides everything, contact darkening included.
static func accendi(world: Node3D, on: bool) -> void:
	var here := world.get_node_or_null(NOME) as MinuteriaPiane
	if here == null:
		return
	here.minuteria.accendi(on)
	if here._mine:
		here._depth.enabled = on
	if not on:
		for ground in here.minuteria.suoli:
			RenderingServer.material_set_param(ground, &"contact_window", Vector3.ZERO)


## Lays the small things around `eye` before it returns: for loading, or after a jump.
static func stendi(world: Node3D, eye: Vector3) -> Minuteria:
	var here := world.get_node_or_null(NOME) as MinuteriaPiane
	if here == null:
		here = MinuteriaPiane.new()
		here.name = String(NOME)
		here._world = world
		world.add_child(here)
		here._start(eye)
	else:
		here.minuteria.show()
		here.raggiungi(eye)
	return here.minuteria


func _start(eye: Vector3) -> void:
	terreno = TerrenoVero.new(_world)
	minuteria = Minuteria.new()
	minuteria.name = "Minuteria"
	var here := (get_script() as Script).resource_path.get_base_dir()
	minuteria.generi = GeneriPiane.crea()
	minuteria.pittura = [load(here + "/sassi_piane.gdshader"), load(here + "/piante_piane.gdshader")]
	minuteria.semina = here + "/semina_piane.glsl"
	minuteria.lato_colore = TerrenoVero.TEXEL_COLORE
	minuteria.lato_contatto = 1280
	minuteria.texel_contatto = 0.015
	# The shadow map of the land has texels of 2 cm and a wide blur: less than this is lost in it.
	minuteria.ombra_minima = 0.11
	_air = _world.get_node("WorldEnvironment") as WorldEnvironment
	_find_depth()
	minuteria.profondita = _depth
	minuteria._rd = RenderingServer.get_rendering_device()
	for i in 2:
		_windows.append(minuteria.finestra_vuota(TerrenoVero.TEXEL_MAPPE, TerrenoVero.LATO / TerrenoVero.TEXEL_MAPPE))
	add_child(minuteria)
	_windows[0].angolo = _corner_for(Vector2(eye.x, eye.z))
	minuteria.prepara_con(_windows[0], _air, _world.get("sun"))
	terreno.usa(minuteria)
	minuteria.hide()  # not in its own photographs
	terreno._make_paints_early()
	terreno.scalda()
	terreno.comincia(_windows[0].angolo, _windows[0])
	terreno.tutto()
	minuteria.scambia(_windows[0])
	minuteria.show()
	_darken_ground(_world.get("terrain"))


func _corner_for(middle: Vector2) -> Vector2:
	return middle.snapped(Vector2.ONE) - Vector2.ONE * TerrenoVero.LATO * 0.5


func _away(from: Vector2) -> float:
	return (minuteria.finestra.angolo + Vector2.ONE * TerrenoVero.LATO * 0.5).distance_to(from)


## Fills the window around `eye` now, whatever it costs, unless the one in use is good.
func raggiungi(eye: Vector3) -> void:
	var at := Vector2(eye.x, eye.z)
	if terreno.lavora():
		terreno.tutto()
		_swap()
	if _away(at) < SPOSTA:
		return
	terreno.comincia(_corner_for(at), _other())
	terreno.tutto()
	_swap()


func _other() -> FinestraMinuta:
	return _windows[1] if minuteria.finestra == _windows[0] else _windows[0]


func _swap() -> void:
	minuteria.scambia(_other())
	scambi += 1


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if not segue or minuteria == null or camera == null or not minuteria.visible:
		return
	var eye := camera.global_position
	if _last_eye.is_finite() and delta > 0.0:
		var now := Vector2(eye.x - _last_eye.x, eye.z - _last_eye.z) / delta
		_speed = _speed.lerp(now, 0.1) if now.length() < 40.0 else Vector2.ZERO
	_last_eye = eye
	var at := Vector2(eye.x, eye.z)
	if terreno.lavora():
		if terreno.passo():
			_swap()
		return
	if _away(at) > SPOSTA:
		var ahead := at + (_speed * ANTICIPO_S).limit_length(ANTICIPO_M)
		if _away(ahead) > SPOSTA:
			terreno.comincia(_corner_for(ahead), _other())


func _find_depth() -> void:
	if _air.compositor == null:
		_air.compositor = Compositor.new()
	for effect in _air.compositor.compositor_effects:
		if effect is FarDepth:
			_depth = effect
			return
	_depth = FarDepth.new()
	_mine = true
	_air.compositor.compositor_effects += [_depth]


func _enter_tree() -> void:
	if minuteria == null:
		return
	if _mine and not _depth in _air.compositor.compositor_effects:
		_air.compositor.compositor_effects += [_depth]


# Leaves the land as it found it: our depth pyramid goes off the compositor, the ground gets its sky back.
func _exit_tree() -> void:
	if minuteria == null:
		return
	for ground in minuteria.suoli:
		RenderingServer.material_set_param(ground, &"contact_window", Vector3.ZERO)
	if _mine and is_instance_valid(_air) and _air.compositor != null:
		_air.compositor.compositor_effects = _air.compositor.compositor_effects.filter(
			func(one: CompositorEffect) -> bool: return one != _depth
		)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and minuteria != null:
		# The one in use goes with Minuteria.
		for window in _windows:
			if window != minuteria.finestra:
				window.libera(RenderingServer.get_rendering_device())


# Two lines in the finished shader of the terrain and one in its light. GroundRelief copies the shader
# when it is put on: so this goes first, and its material joins `suoli`.
func _darken_ground(terrain: Terrain3D) -> void:
	var painted := terrain.material.shader_override
	var ours := painted != null and painted.code.contains("small_light_at")
	if painted == null or not ours and not (painted.code.contains(SOTTO) and painted.code.contains(TESTA) and painted.code.contains(LUCE)):
		push_warning("MinuteriaPiane: the terrain shader changed, no contact darkening")
		minuteria.ombra_contatto = false
		return
	if not ours:
		painted.code = (
			painted.code.replace(TESTA, OMBRA_TESTA + TESTA).replace(SOTTO, OMBRA + SOTTO).replace(LUCE, LUCE_NOSTRA)
		)
	var ground := terrain.material.get_material_rid()
	RenderingServer.material_set_param(ground, &"open_sky", minuteria.cielo_aperto.get_rid())
	minuteria.suoli = [ground]
