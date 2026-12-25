# PROTOTYPE - NOT FOR PRODUCTION
## Puts Minuteria on the real Hollow Plains. From code, once the land is loaded:
##     MinuteriaPiane.stendi(world, camera.global_position)   # again when the eye leaves the middle
##     MinuteriaPiane.accendi(world, false)
## or as the hook of a picture runner: `apply(world, camera)`.
## The things lie on the height that is drawn (DrawnGround when GroundRelief is on), take the colour of
## the ground under them and the light of the storybook shaders, and use the depth pyramid of the
## game (FarDepth): the one already on the compositor, or a new one.
class_name MinuteriaPiane
extends RefCounted

const NOME := ^"Minuteria"
## The window of land moves when the eye is this far from its middle (m): what is born at 28 m still
## finds ground.
const SPOSTA := 3.0
const SOTTO := "	ROUGHNESS = roughness;"
const TESTA := "varying vec3 v_vertex;"
## The little sky that a stone leaves to the earth around it.
const OMBRA_TESTA := """uniform sampler2D open_sky : filter_linear, repeat_disable, hint_default_white;
uniform vec3 contact_window;
"""
const OMBRA := """	vec2 small_at = (v_vertex.xz - contact_window.xy) * contact_window.z;
	vec2 small_in = min(small_at, 1.0 - small_at);
	float small_open = mix(1.0, texture(open_sky, small_at).r, smoothstep(0.0, 0.06, min(small_in.x, small_in.y)));
	ALBEDO *= mix(vec3(0.42, 0.33, 0.33), vec3(1.0), small_open);
"""


static func apply(world: Node3D, camera: Camera3D) -> void:
	stendi(world, camera.global_position)


## Shows or hides everything, contact darkening included.
static func accendi(world: Node3D, on: bool) -> void:
	var small := world.get_node_or_null(NOME) as Minuteria
	if small == null:
		return
	small.accendi(on)
	if not on:
		for ground in small.suoli:
			RenderingServer.material_set_param(ground, &"contact_window", Vector3.ZERO)


## Bakes the window of land around `eye` and lays the small things on it.
static func stendi(world: Node3D, eye: Vector3) -> Minuteria:
	var small := world.get_node_or_null(NOME) as Minuteria
	var step := TerrenoVero.LATO / TerrenoVero.TEXEL_MAPPE
	var middle := Vector2(eye.x, eye.z).snapped(Vector2.ONE)
	if small != null:
		small.show()
		var old := small.angolo + Vector2.ONE * TerrenoVero.LATO * 0.5
		if old.distance_to(middle) < SPOSTA:
			return small
	var corner := middle - Vector2.ONE * TerrenoVero.LATO * 0.5
	if small != null:
		small.hide()  # not in its own photographs
	var land := TerrenoVero.new(world)
	var maps := land.cuoci(corner)
	if OS.has_environment("MINUTERIA_MAPPE"):
		for key: String in ["maschera", "colore"]:
			(maps[key] as Image).save_png("%s/%s_%d_%d.png" % [OS.get_environment("MINUTERIA_MAPPE"), key, corner.x, corner.y])
	if small != null:
		small.show()
		(small.colore as ImageTexture).update(maps.colore)
		small.angolo = corner
		small.aggiorna(maps.altezza, maps.maschera, corner, maps.letto)
		return small
	small = Minuteria.new()
	small.name = String(NOME)
	var here := (land.get_script() as Script).resource_path.get_base_dir()
	small.generi = GeneriPiane.crea()
	small.pittura = [load(here + "/sassi_piane.gdshader"), load(here + "/piante_piane.gdshader")]
	small.semina = here + "/semina_piane.glsl"
	small.angolo = corner
	small.passo = step
	small.colore = ImageTexture.create_from_image(maps.colore)
	var air := world.get_node("WorldEnvironment") as WorldEnvironment
	small.profondita = _far_depth(air)
	world.add_child(small)
	small.prepara(maps.altezza, maps.maschera, corner, step, air, world.get("sun"), maps.letto)
	_darken_ground(world.get("terrain"), small)
	return small


static func _far_depth(air: WorldEnvironment) -> FarDepth:
	if air.compositor == null:
		air.compositor = Compositor.new()
	for effect in air.compositor.compositor_effects:
		if effect is FarDepth:
			return effect
	var made := FarDepth.new()
	air.compositor.compositor_effects += [made]
	return made


# Two lines in the finished shader of the terrain. GroundRelief copies the shader when it is put on:
# so this goes first, and its material joins `suoli`.
static func _darken_ground(terrain: Terrain3D, small: Minuteria) -> void:
	var painted := terrain.material.shader_override
	if painted == null or not painted.code.contains(SOTTO) or not painted.code.contains(TESTA):
		push_warning("MinuteriaPiane: the terrain shader changed, no contact darkening")
		small.ombra_contatto = false
		return
	if not painted.code.contains("contact_window"):
		painted.code = painted.code.replace(TESTA, OMBRA_TESTA + TESTA).replace(SOTTO, OMBRA + SOTTO)
	var ground := terrain.material.get_material_rid()
	RenderingServer.material_set_param(ground, &"open_sky", small.cielo_aperto.get_rid())
	small.suoli = [ground]
