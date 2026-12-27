# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
## Legge i dati del costruttore (json + bin) e ne fa mesh di Godot normali, con i LOD del motore.
## [codeblock]
## var dati := DatiScivolanti.new()
## if dati.carica("/percorso/roccia"):
##     var mesh: ArrayMesh = dati.mesh_insieme(0)
## [/codeblock]
class_name DatiScivolanti
extends RefCounted

const FORMATO: int = (
	RenderingServer.ARRAY_FORMAT_VERTEX
	| RenderingServer.ARRAY_FORMAT_NORMAL
	| RenderingServer.ARRAY_FORMAT_TANGENT
	| RenderingServer.ARRAY_FORMAT_TEX_UV
	| RenderingServer.ARRAY_FORMAT_CUSTOM0
	| RenderingServer.ARRAY_FORMAT_CUSTOM1
	| RenderingServer.ARRAY_FORMAT_INDEX
	| RenderingServer.ARRAY_CUSTOM_RGB_FLOAT << RenderingServer.ARRAY_FORMAT_CUSTOM0_SHIFT
	| RenderingServer.ARRAY_CUSTOM_RGBA8_UNORM << RenderingServer.ARRAY_FORMAT_CUSTOM1_SHIFT
	| RenderingServer.ARRAY_FLAG_COMPRESS_ATTRIBUTES
	| RenderingServer.ARRAY_FLAG_FORMAT_CURRENT_VERSION
)
const BYTE_POSIZIONE := 8
const BYTE_NORMALE := 4
const BYTE_ATTRIBUTI := 20
const ANGOLO_IMPORTATORE := 60.0 ## Quello di serie dell'importatore, in gradi.

var info: Dictionary
var _bin: PackedByteArray
var _base: String


## Carica [param base].json e [param base].bin. Falso se mancano.
func carica(base: String) -> bool:
	var testo := FileAccess.get_file_as_string(base + ".json")
	_bin = FileAccess.get_file_as_bytes(base + ".bin")
	if testo.is_empty() or _bin.is_empty():
		push_error("Dati assenti: %s. Eseguire costruttore/costruisci.sh" % base)
		return false
	info = JSON.parse_string(testo)
	_base = base
	return true


## Quanti insiemi: i pezzi, più (ultima) la mesh unica per il lontano se [code]salto >= 0[/code].
func quanti() -> int:
	return (info.insiemi as Array).size()


## Livello da cui la mesh unica sostituisce i pezzi, -1 se l'oggetto è un pezzo solo.
func salto() -> int:
	return int(info.salto)


## Errore in metri a cui si passa al livello [param k].
func chiave(k: int) -> float:
	return float(info.chiave[k])


## Distanza massima (m) fra un vertice del passo [param k] e il punto più vicino della scatola del suo pezzo.
func diametro(k: int) -> float:
	return float(info.diametro[k])


## Quanti livelli ha l'oggetto, il denso compreso.
func livelli() -> int:
	return (info.chiave as Array).size()


## Scatola di un insieme, uguale per tutti i suoi livelli.
func scatola(i: int) -> AABB:
	var b: Array = info.insiemi[i].box
	return AABB(Vector3(b[0], b[1], b[2]), Vector3(b[3], b[4], b[5]))


## Mesh con tutti i livelli dell'insieme come LOD di Godot: è il motore a scegliere, a [code]chiave[k][/code].
func mesh_insieme(i: int) -> ArrayMesh:
	var s: Dictionary = info.insiemi[i]
	var livelli: Array = s.livelli
	var lods: Array[Dictionary] = []
	for l: int in range(1, livelli.size()):
		if int(livelli[l][1]) > 0:
			lods.append({"edge_length": chiave(int(s.da) + l), "index_data": _indici(s, l)})
	return _mesh(s, int(s.n), 0, lods)


## Mesh di un solo livello, senza LOD e con i soli vertici che usa: per un MultiMesh per livello.
func mesh_livello(i: int, livello: int) -> ArrayMesh:
	var s: Dictionary = info.insiemi[i]
	return _mesh(s, int(s.livelli[livello][2]), livello, [])


## Il modello denso intero come lo farebbe l'importatore di Godot, con i suoi LOD automatici: è il confronto con oggi.
## Con [code]lod_bias[/code] altissimo è anche la verità densa. Serve solo alle prove.
func mesh_importatore() -> ArrayMesh:
	var f := FileAccess.open(_base + ".densa", FileAccess.READ)
	var n := f.get_32()
	var ni := f.get_32()
	var a: Array = []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = f.get_buffer(n * 12).to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = f.get_buffer(n * 12).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = f.get_buffer(n * 8).to_vector2_array()
	a[Mesh.ARRAY_TANGENT] = f.get_buffer(n * 16).to_float32_array()
	a[Mesh.ARRAY_INDEX] = f.get_buffer(ni * 4).to_int32_array()
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	im.generate_lods(ANGOLO_IMPORTATORE, ANGOLO_IMPORTATORE, [])
	return im.get_mesh()


## Byte sulla scheda di una mesh: vertici + attributi + indici di ogni livello.
static func peso(mesh: Mesh) -> int:
	var totale := 0
	for s: int in RenderingServer.mesh_get_surface_count(mesh.get_rid()):
		var d := RenderingServer.mesh_get_surface(mesh.get_rid(), s)
		totale += (d.vertex_data as PackedByteArray).size() + (d.index_data as PackedByteArray).size()
		totale += (d.get("attribute_data", PackedByteArray()) as PackedByteArray).size()
		for l: Dictionary in d.get("lods", []):
			totale += (l.index_data as PackedByteArray).size()
	return totale


## Triangoli di un livello di un insieme.
func triangoli(i: int, livello: int) -> int:
	return int(info.insiemi[i].livelli[livello][1]) / 3


## Passa al materiale la griglia e le soglie di questo oggetto.
func prepara(m: ShaderMaterial) -> void:
	var o: Array = info.origine
	var l: Array = info.lato
	m.set_shader_parameter(&"origine", Vector3(o[0], o[1], o[2]))
	m.set_shader_parameter(&"passo", Vector3(l[0], l[1], l[2]) / 65535.0)
	m.set_shader_parameter(&"fine", float(info.fine))
	m.set_shader_parameter(&"uv_origine", Vector2(info.uv_origine[0], info.uv_origine[1]))
	m.set_shader_parameter(&"uv_lato", Vector2(info.uv_lato[0], info.uv_lato[1]))
	var c := PackedFloat32Array(info.chiave)
	var d := PackedFloat32Array(info.diametro)
	c.resize(9)
	d.resize(9)
	m.set_shader_parameter(&"chiave", c)
	m.set_shader_parameter(&"diametro", d)


func _indici(s: Dictionary, livello: int) -> PackedByteArray:
	var l: Array = s.livelli[livello]
	var byte := 2 if int(s.n) <= 65536 else 4
	return _bin.slice(int(l[0]), int(l[0]) + int(l[1]) * byte)


func _mesh(s: Dictionary, n: int, livello: int, lods: Array[Dictionary]) -> ArrayMesh:
	var tutti := int(s.n)
	var v := int(s.v)
	var a := int(s.a)
	var vertici := _bin.slice(v, v + n * BYTE_POSIZIONE)
	vertici.append_array(
		_bin.slice(v + tutti * BYTE_POSIZIONE, v + tutti * BYTE_POSIZIONE + n * BYTE_NORMALE)
	)
	var indici := _indici(s, livello)
	if tutti > 65536 and n <= 65536: # Godot vuole indici a 16 bit sotto i 65537 vertici
		var corti := PackedByteArray()
		corti.resize(indici.size() / 2)
		for i: int in indici.size() / 4:
			corti.encode_u16(i * 2, indici.decode_u32(i * 4))
		indici = corti
	var o: Array = info.origine
	var l: Array = info.lato
	var mesh := ArrayMesh.new()
	RenderingServer.mesh_add_surface(mesh.get_rid(), {
		"primitive": RenderingServer.PRIMITIVE_TRIANGLES,
		"format": FORMATO,
		"vertex_data": vertici,
		"attribute_data": _bin.slice(a, a + n * BYTE_ATTRIBUTI),
		"vertex_count": n,
		"index_data": indici,
		"index_count": int(s.livelli[livello][1]),
		# scatola dell'oggetto intero: la quantizzazione è la stessa in ogni pezzo, quindi i bordi coincidono
		"aabb": AABB(Vector3(o[0], o[1], o[2]), Vector3(l[0], l[1], l[2])),
		"uv_scale": Vector4.ZERO,
		"lods": lods,
	})
	var b: Array = s.box
	mesh.custom_aabb = AABB(Vector3(b[0], b[1], b[2]), Vector3(b[3], b[4], b[5]))
	return mesh
