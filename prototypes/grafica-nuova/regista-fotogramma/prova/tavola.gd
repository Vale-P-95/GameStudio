# PROTOTYPE - NOT FOR PRODUCTION
## Compone confronto.jpg dai file in misure/ (serve un display: ./esegui.sh tavola).
extends Node

const SIZE := Vector2i(1600, 1920)


func _ready() -> void:
	var port := SubViewport.new()
	port.size = SIZE
	port.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(port)
	var sheet := Sheet.new()
	sheet.size = SIZE
	port.add_child(sheet)
	for i in 4:
		await RenderingServer.frame_post_draw
	port.get_texture().get_image().save_jpg("res://confronto.jpg", 0.9)
	get_tree().quit()


class Sheet:
	extends Control

	const MODES: Array[String] = [
		"subito", "fisso", "regista_senza_worker", "regista_senza_anticipo", "regista"
	]
	const SCENARIOS := {
		"cavalcata": "Cavalcata: 16 m/s, resto del gioco 9 ms",
		"affanno": "Affanno: 32 m/s, resto del gioco 12 ms",
		"limite": "Limite: 48 m/s, resto del gioco 12 ms",
	}
	const INK := Color("3b2a1e")
	const BEFORE := Color("b5462f")
	const AFTER := Color("2f6f73")

	var font := ThemeDB.fallback_font
	# Le texture devono vivere oltre _draw, o al disegno risultano bianche.
	var _textures: Array[ImageTexture] = []

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("f1e8d5"))
		_text(Vector2(40, 50), "Regista del fotogramma: tempo occupato per fotogramma (cloud, solo CPU, headless: valori relativi)", 26)
		_text(Vector2(40, 82), "rosso = fisso (2 celle per fotogramma, come GrassRing)    verde = regista    linea tratteggiata = 16,7 ms    primo di 3 giri", 18)
		_series("cavalcata", Rect2(90, 120, 1470, 280))
		_series("affanno", Rect2(90, 450, 1470, 280))
		_table(780)
		_shots(1310)

	func _text(at: Vector2, text: String, points := 18, color := INK) -> void:
		draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, points, color)

	func _load(path: String) -> Dictionary:
		var text := FileAccess.get_file_as_string(path)
		return {} if text.is_empty() else JSON.parse_string(text)

	func _series(scenario: String, box: Rect2) -> void:
		var top := 60.0
		_text(box.position + Vector2(0, -8), SCENARIOS[scenario], 20)
		draw_rect(box, Color("fbf6ea"))
		for ms: float in [0.0, 20.0, 40.0, 60.0]:
			var y := box.end.y - ms / top * box.size.y
			draw_line(Vector2(box.position.x, y), Vector2(box.end.x, y), Color(INK, 0.15))
			_text(Vector2(40, y + 6), "%d ms" % ms, 15)
		for pair: Array in [["fisso", BEFORE], ["regista", AFTER]]:
			var data := _load("res://misure/%s_%s_1.json" % [scenario, pair[0]])
			var values: Array = data["serie"]
			var points := PackedVector2Array()
			for i in values.size():
				points.append(Vector2(
					box.position.x + box.size.x * i / values.size(),
					box.end.y - minf(values[i], top) / top * box.size.y))
			draw_polyline(points, Color(pair[1], 0.9), 1.0)
		var line := box.end.y - 16.7 / top * box.size.y
		draw_dashed_line(Vector2(box.position.x, line), Vector2(box.end.x, line), INK, 2.0, 10.0)
		_text(Vector2(box.position.x, box.end.y + 18), "1800 fotogrammi (30 s di percorso)", 14)

	func _median(values: Array) -> float:
		values.sort()
		return values[values.size() / 2]

	func _table(y: float) -> void:
		_text(Vector2(40, y), "Mediana di 3 giri. Mancanti = oggetti assenti entro 44 m, somma su tutti i fotogrammi (mediana / peggiore).", 20)
		var columns: Array[float] = [40, 360, 500, 640, 780, 920, 1110, 1300]
		var heads := ["modo", "media", "p95", "p99", "picco", "oltre 16,7 ms", "p99 dei lavori", "mancanti"]
		y += 36
		for scenario: String in SCENARIOS:
			_text(Vector2(40, y), SCENARIOS[scenario], 19)
			y += 26
			for i in heads.size():
				_text(Vector2(columns[i], y), heads[i], 15, Color(INK, 0.7))
			y += 22
			for mode in MODES:
				var runs: Array[Dictionary] = []
				for run in [1, 2, 3]:
					var data := _load("res://misure/%s_%s_%d.json" % [scenario, mode, run])
					if not data.is_empty():
						runs.append(data)
				if runs.is_empty():
					continue
				var color := BEFORE if mode == "fisso" else (AFTER if mode == "regista" else INK)
				_text(Vector2(columns[0], y), mode.replace("_", " "), 17, color)
				var keys := ["media", "p95", "p99", "picco", "oltre_16_7", "lavori_p99"]
				for i in keys.size():
					var value := _median(runs.map(func(r: Dictionary) -> float: return r[keys[i]]))
					var shape := "%d" if keys[i] == "oltre_16_7" else "%.1f"
					_text(Vector2(columns[i + 1], y), shape % value, 17, color)
				var lost: Array = runs.map(func(r: Dictionary) -> int: return int(r["mancanti_totale"]))
				_text(Vector2(columns[7], y), "%d / %d" % [_median(lost.duplicate()), lost.max()], 17, color)
				y += 22
			y += 12

	func _shots(y: float) -> void:
		_text(Vector2(40, y), "Stessa vista in movimento (lavapipe, cavalcata, fotogrammi 330 / 345 / 360): differenza misurata 0 pixel, stesse draw call e primitive.", 20)
		y += 12
		for row: Array in [["fisso", BEFORE], ["regista", AFTER]]:
			var x := 40.0
			for at in [330, 345, 360]:
				var image := Image.load_from_file("res://misure/cavalcata_%s_%d.png" % [row[0], at])
				_textures.append(ImageTexture.create_from_image(image))
				draw_texture_rect(_textures[-1], Rect2(x, y, 500, 281), false)
				x += 510
			_text(Vector2(48, y + 24), row[0], 20, row[1])
			y += 290
