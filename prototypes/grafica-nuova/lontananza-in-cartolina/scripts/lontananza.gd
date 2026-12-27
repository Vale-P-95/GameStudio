# PROTOTYPE - NOT FOR PRODUCTION
## "Lontananza in cartolina": cio' che sta oltre `raggio` viene disegnato un settore per
## volta in una cache colore+distanza e ricomposto dietro la scena vicina con parallasse.
##
## Uso:
## [codeblock]
## var l := Lontananza.new()
## l.camera = $Camera3D
## l.raggio = 150.0
## add_child(l)          # dopo il primo giro di settori la camera si ferma a `raggio`
## l.aggiorna()          # una volta per fotogramma, DOPO aver mosso la camera
## l.invalida()          # dopo un teletrasporto o un cambio brusco di luce
## l.queue_free()        # ripristina il piano lontano della camera
## [/codeblock]
## Solo thread principale.
class_name Lontananza
extends Node3D

## Livello visivo riservato al quadro di ricomposizione (le camere di cache lo ignorano).
const LIVELLO := 1 << 19

## Camera del gioco.
var camera: Camera3D
## Profondita' di vista (metri) a cui si ferma la camera principale.
@export var raggio := 150.0
## Ampiezza della dissolvenza fra vicino e lontano (metri).
@export var fascia := 15.0
@export_range(6, 16) var settori := 8
## Margine oltre 360/settori, per lato (gradi): copre la parallasse ai bordi.
@export var margine_gradi := 3.0
## Apertura verticale di ogni settore (gradi).
@export var apertura_verticale := 70.0
## Densita' della cache rispetto ai pixel dello schermo al centro.
@export var sovracampionamento := 1.5
@export_range(1, 8) var iterazioni := 3
## Spostamento (in pixel di parallasse a `raggio`) sotto il quale non si ridisegna nulla.
@export var soglia_pixel := 6.0
## Fattore sulla soglia per i settori fuori dalla vista.
@export var pigrizia_alle_spalle := 4.0

## Fotogrammi dopo i quali un settore va ridisegnato anche a camera ferma, per luce del
## giorno o vento (0 = mai). Esempio: [code]lont.eta_massima = 240[/code] (4 s a 60 fps).
@export var eta_massima := 0

## Settore ridisegnato nell'ultimo fotogramma (-1 = nessuno).
var ultimo_settore := -1
## Quanti ridisegni di settore dall'avvio.
var ridisegni := 0
var vista: SubViewport
var cattura: CatturaLontananza

var _occhio: Camera3D
var _mat: ShaderMaterial
var _quadro: MeshInstance3D
var _origini: Array[Vector3] = []
var _presi: PackedByteArray = []
var _lontano_originale := 4000.0
var _fotogramma := 0
var _nato: PackedInt32Array = []
var _o: PackedVector4Array = []
var _r: PackedVector4Array = []
var _u: PackedVector4Array = []
var _f: PackedVector4Array = []
var _ang_pixel := 0.001


func _ready() -> void:
	_lontano_originale = camera.far
	var schermo := Vector2(get_viewport().get_visible_rect().size)
	var fuoco := schermo.y * 0.5 / tan(deg_to_rad(camera.fov) * 0.5)
	_ang_pixel = 1.0 / fuoco
	var tan_m := Vector2(
		tan(deg_to_rad(180.0 / settori + margine_gradi)), tan(deg_to_rad(apertura_verticale * 0.5))
	)
	var dim := Vector2i((tan_m * 2.0 * fuoco * sovracampionamento).ceil())

	cattura = CatturaLontananza.new(dim, settori)
	vista = SubViewport.new()
	vista.size = dim
	vista.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vista.positional_shadow_atlas_size = 0
	add_child(vista)
	_occhio = Camera3D.new()
	_occhio.keep_aspect = Camera3D.KEEP_HEIGHT
	_occhio.fov = apertura_verticale
	_occhio.cull_mask = camera.cull_mask & ~LIVELLO
	# Il piano vicino e' piatto: agli angoli del settore deve restare sotto raggio - fascia.
	var coseni := cos(atan(tan_m.x)) * cos(atan(tan_m.y))
	_occhio.near = maxf(1.0, (raggio - fascia - 8.0) * coseni)
	_occhio.far = _lontano_originale
	_occhio.compositor = Compositor.new()
	_occhio.compositor.compositor_effects = [cattura]
	vista.add_child(_occhio)
	_occhio.current = true
	cattura.vicino = _occhio.near
	cattura.lontano = _occhio.far

	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/ricomponi.gdshader")
	_mat.render_priority = -128
	_mat.set_shader_parameter(&"c_colore", cattura.colore)
	_mat.set_shader_parameter(&"c_dist", cattura.distanza)
	_mat.set_shader_parameter(&"n_settori", settori)
	_mat.set_shader_parameter(&"tan_mezzo", tan_m)
	_mat.set_shader_parameter(&"dim_cache", Vector2(dim))
	_mat.set_shader_parameter(&"raggio", raggio)
	_mat.set_shader_parameter(&"fascia", fascia)
	_mat.set_shader_parameter(&"ang_pixel", _ang_pixel)
	_mat.set_shader_parameter(&"iterazioni", iterazioni)
	_quadro = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	_quadro.mesh = q
	_quadro.material_override = _mat
	_quadro.layers = LIVELLO
	_quadro.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	_quadro.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_quadro.visible = false
	add_child(_quadro)

	_origini.resize(settori)
	_nato.resize(settori)
	_o.resize(16)
	_r.resize(16)
	_u.resize(16)
	_f.resize(16)
	invalida()


## Butta la cache: la camera torna a disegnare tutto finche' i settori non sono pronti.
func invalida() -> void:
	_presi.resize(settori)
	_presi.fill(0)
	_quadro.visible = false
	camera.far = _lontano_originale


## Vero quando la cache e' completa e la camera principale si ferma a `raggio`.
func pronta() -> bool:
	return _quadro.visible


## Sceglie e programma al massimo un settore da ridisegnare in questo fotogramma.
func aggiorna() -> void:
	ultimo_settore = -1
	_fotogramma += 1
	var scelto := -1
	var migliore := 0.0
	var avanti := -camera.global_basis.z
	var qui := camera.global_position
	for k in settori:
		var punteggio := 1e9 - k
		if _presi[k] == 1:
			var px := qui.distance_to(_origini[k]) / raggio / _ang_pixel
			# I settori davanti agli occhi invecchiano piu' in fretta di quelli alle spalle.
			var a := TAU * k / settori
			var davanti := Vector3(sin(a), 0, -cos(a)).dot(avanti)
			if px < soglia_pixel * (1.0 if davanti > 0.2 else pigrizia_alle_spalle):
				if eta_massima <= 0 or _fotogramma - _nato[k] < eta_massima:
					continue
				px = soglia_pixel
			punteggio = px * (1.0 + 1.5 * maxf(davanti, 0.0))
		if punteggio > migliore:
			migliore = punteggio
			scelto = k
	if scelto < 0:
		return
	var angolo := TAU * scelto / settori
	var fronte := Vector3(sin(angolo), 0, -cos(angolo))
	var destra := Vector3(cos(angolo), 0, sin(angolo))
	_occhio.global_transform = Transform3D(Basis(destra, Vector3.UP, -fronte), qui)
	cattura.strato = scelto
	vista.render_target_update_mode = SubViewport.UPDATE_ONCE
	_origini[scelto] = qui
	_o[scelto] = Vector4(qui.x, qui.y, qui.z, 0)
	_r[scelto] = Vector4(destra.x, destra.y, destra.z, 0)
	_u[scelto] = Vector4(0, 1, 0, 0)
	_f[scelto] = Vector4(fronte.x, fronte.y, fronte.z, 0)
	_presi[scelto] = 1
	_nato[scelto] = _fotogramma
	ultimo_settore = scelto
	ridisegni += 1
	_mat.set_shader_parameter(&"s_o", _o)
	_mat.set_shader_parameter(&"s_r", _r)
	_mat.set_shader_parameter(&"s_u", _u)
	_mat.set_shader_parameter(&"s_f", _f)
	if not _presi.has(0):
		_quadro.visible = true
		camera.far = raggio


func _exit_tree() -> void:
	if camera != null and is_instance_valid(camera):
		camera.far = _lontano_originale
	RenderingServer.call_on_render_thread(cattura.libera)
