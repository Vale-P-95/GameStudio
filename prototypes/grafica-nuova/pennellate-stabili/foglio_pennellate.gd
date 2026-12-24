# PROTOTYPE - NOT FOR PRODUCTION
## Foglio di pennellate procedurale, periodico, dipinto una volta all'avvio.
## Canali: R valore dei ciuffi verticali, G fianco della loro massa (quale lato guarda +u),
## B valore delle pennellate stese (suolo), A il fianco della loro chiazza.
## Il valore 0,5 è neutro: sopra è luce, sotto è ombra. Ogni canale ha media 0,5,
## cosi' l'effetto non schiarisce ne' scurisce l'immagine.
class_name FoglioPennellate
extends RefCounted

## Lato del foglio in texel (potenza di due).
const LATO := 512
## Lunghezza tipica di un tratto in texel: serve a tradurre i pixel a schermo in metri.
const TRATTO := 40.0


## Dipinge il foglio, con mipmap. Deterministico a parità di seme.
static func dipingi(seme: int = 7) -> Image:
	var caso := RandomNumberGenerator.new()
	caso.seed = seme
	var ritti := _ciuffi(caso)
	var stesi := _stesi(caso)
	var canali: Array = [ritti[0], ritti[1], stesi[0], stesi[1]]
	var dati := PackedByteArray()
	dati.resize(LATO * LATO * 4)
	for c in 4:
		var canale: PackedFloat32Array = canali[c]
		var media := 0.0
		for v in canale:
			media += v
		media /= canale.size()
		for i in LATO * LATO:
			dati[i * 4 + c] = int(clampf(canale[i] - media + 0.5, 0.0, 1.0) * 255.0 + 0.5)
	var foglio := Image.create_from_data(LATO, LATO, false, Image.FORMAT_RGBA8, dati)
	foglio.generate_mipmaps()
	return foglio


static func _tela() -> Array:
	var valore := PackedFloat32Array()
	var fianco := PackedFloat32Array()
	valore.resize(LATO * LATO)
	fianco.resize(LATO * LATO)
	valore.fill(0.42)
	fianco.fill(0.5)
	return [valore, fianco]


## Un tratto affusolato da `a` a `b`; il valore va da `va` (inizio) a `vb` (punta).
static func _tratto(tela: Array, a: Vector2, b: Vector2, largo: float, va: float, vb: float, fianco: float) -> void:
	var asse := b - a
	var lungo2 := maxf(asse.length_squared(), 1.0)
	var da := Vector2i((a.min(b) - Vector2(largo, largo)).floor())
	var fino := Vector2i((a.max(b) + Vector2(largo, largo)).ceil())
	for y in range(da.y, fino.y + 1):
		for x in range(da.x, fino.x + 1):
			var p := Vector2(x + 0.5, y + 0.5)
			var t := clampf((p - a).dot(asse) / lungo2, 0.0, 1.0)
			# Più grosso a un terzo del tratto, a punta in fondo.
			var meta := largo * (0.45 + 0.55 * sin(PI * minf(t * 0.8 + 0.15, 1.0)))
			var copre := clampf((meta - p.distance_to(a + asse * t)) * 0.7, 0.0, 1.0)
			if copre <= 0.0:
				continue
			var i := posmod(y, LATO) * LATO + posmod(x, LATO)
			tela[0][i] = lerpf(tela[0][i], lerpf(va, vb, t), copre)
			tela[1][i] = lerpf(tela[1][i], fianco, copre)


## Masse di ciuffi: ogni massa e' una cupola di tratti dal basso verso l'alto.
## La cupola decide il chiaroscuro (in alto luce, in basso ombra) e il fianco (sinistra o
## destra), che lo shader volge verso il sole. La riga 0 è l'alto.
static func _ciuffi(caso: RandomNumberGenerator) -> Array:
	var tela := _tela()
	const RIGHE := 6
	var passo := float(LATO) / RIGHE
	# Dall'alto in basso: le masse davanti coprono il piede di quelle dietro.
	for r in RIGHE:
		for c in RIGHE:
			var centro := Vector2(c + (r % 2) * 0.5 + caso.randf_range(0.2, 0.8), r + caso.randf_range(0.2, 0.8)) * passo
			var raggio := Vector2(0.62, 0.52) * passo * caso.randf_range(0.8, 1.2)
			var tono := caso.randf_range(-0.05, 0.05)
			# Ciuffetti dall'alto in basso dentro la massa.
			for riga in 5:
				for k in 6:
					var q := Vector2((k + caso.randf()) / 6.0, (riga + caso.randf()) / 5.0) * 2.0 - Vector2.ONE
					if q.length() > 1.15:
						continue
					var piede := centro + q * raggio + Vector2(0, TRATTO * 0.3)
					var punta := piede + Vector2(q.x * 0.5 + caso.randf_range(-0.2, 0.2), -1.0) * caso.randf_range(0.45, 0.75) * TRATTO
					var v := 0.5 + tono - q.y * 0.24 + caso.randf_range(-0.04, 0.04)
					_tratto(tela, piede, punta, caso.randf_range(4.0, 6.5), v - 0.09, v + 0.1,
							0.5 + clampf(q.x, -1.0, 1.0) * 0.42)
	return tela


## Pennellate stese: tocchi larghi e bassi, raggruppati in chiazze di luce e d'ombra.
static func _stesi(caso: RandomNumberGenerator) -> Array:
	var tela := _tela()
	var chiazze := FastNoiseLite.new()
	chiazze.seed = caso.randi()
	chiazze.frequency = 1.0
	for n in 2100:
		var centro := Vector2(caso.randf(), caso.randf()) * LATO
		# Rumore letto su un toro, così il foglio resta periodico.
		var a := centro / LATO * TAU
		var gruppo := chiazze.get_noise_3d(cos(a.x) * 0.8 + sin(a.y) * 0.3, sin(a.x) * 0.8, cos(a.y) * 0.8)
		var v := 0.5 + gruppo * 0.45 + caso.randf_range(-0.2, 0.2)
		# Fianco: pendenza lungo u della stessa chiazza, cosi' ogni gruppo ha un lato in luce.
		var a1 := (centro.x - 24.0) / LATO * TAU
		var a2 := (centro.x + 24.0) / LATO * TAU
		var prima := chiazze.get_noise_3d(cos(a1) * 0.8 + sin(a.y) * 0.3, sin(a1) * 0.8, cos(a.y) * 0.8)
		var poi := chiazze.get_noise_3d(cos(a2) * 0.8 + sin(a.y) * 0.3, sin(a2) * 0.8, cos(a.y) * 0.8)
		var fianco := 0.5 + clampf((prima - poi) * 1.4, -0.45, 0.45)
		if n % 3 == 0:
			# Ciuffetto in piedi: rompe le righe orizzontali, scuro al piede e chiaro in punta.
			var su := Vector2(caso.randf_range(-0.45, 0.45), -1.0) * caso.randf_range(0.35, 0.65) * TRATTO
			_tratto(tela, centro, centro + su, caso.randf_range(2.5, 4.5), v - 0.16, v + 0.18, fianco)
			continue
		var verso := Vector2.from_angle(caso.randf_range(-0.6, 0.6)) * caso.randf_range(0.12, 0.34) * TRATTO
		var largo := caso.randf_range(4.0, 7.5)
		# L'ombra sotto e la luce sopra: il tocco si legge come un piccolo rilievo.
		_tratto(tela, centro - verso + Vector2(0, largo * 0.8), centro + verso + Vector2(0, largo * 0.8),
				largo * 0.8, v - 0.13, v - 0.13, fianco)
		_tratto(tela, centro - verso, centro + verso, largo, v + 0.02, v + 0.1, fianco)
	return tela
