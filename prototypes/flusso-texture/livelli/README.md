<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Livelli: in memoria solo i mip che servono

**Ipotesi:** si può tenere di ogni texture solo la parte di catena dei mip che la vista richiede, senza toccare shader, materiali o motore, e senza che si veda.
**Stato:** concluso nel corridoio di prova. Regge: 672 MB diventano 251 al massimo, immagine uguale finché i livelli arrivano in tempo. Non ancora provato sulla GTX 1660 Super né nel gioco.

![confronto](confronto.jpg)

## Come funziona
1. Un caricatore messo davanti a quello del motore apre ogni `.ctex` e ne carica solo la coda (lato 256, circa 90 KB). Dà una vera `CompressedTexture2D` che dichiara la misura piena.
2. Ogni fotogramma lo streamer riceve `{percorso: livello}`, da chiunque, e decide che cosa caricare o scartare entro un tetto in byte.
3. Un solo thread legge dal file e crea la texture; il principale fa solo lo scambio (`texture_replace`). Il RID resta lo stesso, quindi i materiali non cambiano.
4. Se il fabbisogno non sta nel tetto, tutti i livelli diventano più grossolani della stessa quantità (`bias`).

| File | Che cosa fa |
|---|---|
| `texture_streamer.gd` | Il nodo da usare. |
| `streamed_texture_loader.gd`, `ctex_chain.gd` | Caricatore; lettura dei livelli dal file. |
| `stream_policy.gd` | Le decisioni, senza grafica: tetto, precedenze, gruppi. |
| `demo.gd`, `bench.gd`, `simple_need.gd`, `make_textures.gd` | Solo per le prove. |

## API
```gdscript
# _init() of the FIRST autoload: what is loaded earlier is not streamed
streamer = TextureStreamer.new()
streamer.always_full = ["res://ui/*", "res://assets/art/environments/terrain/*"]   # never streamed
streamer.budget_bytes = 1500 << 20
streamer.upload_bytes_per_frame = 16 << 20   # average
streamer.drop_after = 1.0                    # seconds
streamer.uncovered_after = 2.0               # seconds before an unknown texture goes to full size
streamer.install()
add_child(streamer)
# once per material, when the scene is ready
streamer.link_material(material)             # or link(paths)
# the paths that somebody measures, seen or not; again when the list changes
streamer.cover(paths)
# every frame, main thread
streamer.submit(levels)                      # {path: float} or {path: Vector2(level, pixels)}
streamer.step()
streamer.stats()                             # memory, debt, bias, times, uncovered, what is not streamed and why
streamer.exclude("res://ui/*")               # later on, path or pattern (it blocks); include() undoes it
streamer.uninstall()                         # full size back (it blocks); uninstall(false) leaves it as is
```
Un percorso assente da `submit` vuol dire «non serve», ma solo se qualcuno l'ha chiesto almeno una volta o l'ha nominato in `cover`. Gli altri sono **sconosciuti** (decal, proiettori, cielo, GridMap): dopo `uncovered_after` secondi tornano a piena risoluzione, dopo i bisogni veri e solo nello spazio che questi lasciano. I loro byte sono in `stats().uncovered`, i nomi in `uncovered_paths`.

**`get_image()` dà la copia piccola**, mentre `get_width()` dichiara la piena. Chi copia i pixel (Terrain3D con le sue `Texture2DArray`, atlanti, mappe di altezza lette da script) resterebbe piccolo per sempre: i suoi file vanno in `always_full`, come il terreno qui sopra. L'elenco parte vuoto e va riempito prima di `install()`.

Nuovi rispetto a prima: `always_full`, `uncovered_after`, `cover()`, le due voci di `stats()`. Cambia `free()` del nodo: riporta le texture a piena risoluzione.

## Insieme a `bisogno/`
Provato in `tests/import_project/headless_check.gd`. Gli script dei due pezzi vanno messi nello stesso progetto.
```gdscript
# world loaded, camera ready
var need := SceneNeed.new()
get_tree().node_added.connect(need.add)
get_tree().node_removed.connect(need.remove)
need.refresh(world)                          # while loading: about 0.05 ms a node, 10-50 ms a new mesh
streamer.cover(need.paths())
need.begin(need.poses(camera))

func _process(_delta: float) -> void:
	if need.step(500):                       # microseconds; true when a round is complete
		streamer.cover(need.paths())
		streamer.submit(need.levels)
		need.begin(need.poses(camera, velocity, spin, 0.5))
	streamer.step()

# before a land is unloaded
need.forget(land)
```
Senza i pixel la precedenza va alla sola sfocatura.

## Avvio
```
godot --headless --path . --import                      # la prima volta
godot --headless --path . -s make_textures.gd           # 705 MB in /tmp/flusso-livelli
godot --headless --path . -s tests/test_policy.gd       # 18 prove
bash tests/import_project/run.sh                        # PNG importati davvero: 8 prove senza schermo, poi 27 controlli
bash tests/import_project/run.sh --headless-only        # solo le prime
bash runs.sh [nome...] && python3 table.py              # tabella (30-40 minuti in tutto)
```

## Misure
42 texture: 14 materiali con colore 4K BC7, normali 4K BC5, ORM 2K BC7. 960x540, lavapipe, 70 m di cammino e poi un salto all'inizio. Tempo simulato a 60 fotogrammi al secondo, disco simulato a 500 MB/s, anticipo 0,4 s, 8 MB per fotogramma, salvo indicazione. Memoria: `RenderingDevice.get_memory_usage(MEMORY_TEXTURES)`; `RENDERING_INFO_TEXTURE_MEM_USED` dà lo stesso picco. "In debito" = almeno una texture più grossolana del necessario.

| Prova | Memoria media / picco | Fotogrammi in debito | Salto: tutto nitido dopo |
|---|---|---|---|
| Tutto caricato | 672 / 672 MB | 0 | 0 |
| 5 m/s, tetto 256 | 222 / 251 | 1 / 840 | 60 fotogrammi |
| 9 m/s, tetto 256 | 226 / 251 | 18 / 466, di 1 livello | 60 |
| 5 m/s, scarto dopo 1 s | 185 / 238 | 0 / 840 | 26 |
| **9 m/s, scarto dopo 1 s, anticipo 0,6 s** | **215 / 251** | **0 / 466** | **29** |
| 9 m/s, disco 2000 MB/s, 32 MB per fotogramma | 226 / 251 | 0 / 466 | 49 |
| 9 m/s, disco 100 MB/s | 223 / 251 | 397 / 466, fino a 4 livelli | mai in 90 |
| 5 m/s, tetto 128 (non basta) | 109 / 128 | 710 / 840, di 1 livello | mai in 90 |

Dopo il salto, con disco da 500 MB/s, i primi 2 fotogrammi sono sfocati di 4 livelli; poi mancano al massimo 2 livelli. Il salto va coperto con una dissolvenza.

**Immagine**, disegnando lo stesso fotogramma nei due modi (ogni 10 fotogrammi, più tutti quelli con uno scambio o in debito, non tutti i 930):

| | Fotogrammi | Diversi | Differenza massima (0-255) |
|---|---|---|---|
| In tempo, 5 e 9 m/s, salto compreso | 288 | 2 | 1 |
| In ritardo, in cammino a 5 e 9 m/s | 19 | 2 | 17 |
| In ritardo, dopo il salto | 60 | 42 | 107 |
| In ritardo, tetto 128, in cammino | 710 | 413 | 144 |

**Tempo sul thread principale** (macchina condivisa e carica):
- `step()` con 42 texture: mediana 0,10-0,14 ms; 99° percentile 0,3-4 ms, massimo 14 ms, che varia con il carico della macchina.
- Solo le decisioni: 0,4 ms con 200 texture, 1,4 con 500, 2,1 con 1000. **Con molte texture conviene C++ o non farlo a ogni fotogramma.**
- Scambi di un fotogramma (al massimo 3 texture): mediana 0,03 ms. Cresce con i materiali che usano la texture: 0,14 ms con 50, 0,55 con 200, 2,6 con 1000. Tre mappe insieme costano quasi come una (0,58 con 200). Il lavoro che resta al disegno successivo qui non si misura bene: `GODOT.md` ha trovato di più, circa 0,03 ms a materiale.

## Limiti
- **I 16,7 ms sulla scheda vera non sono provati.** Un materiale scambiato intero manda fino a 48 MB in un solo fotogramma: `upload_bytes_per_frame` è una media, non un massimo. `swap_together = false` (prima di `link`) scende a 21 MB e nel corridoio dà lo stesso ritardo (17 / 466). Da decidere sul PC.
- Il tetto conta solo le texture seguite. Restano fuori: file non BC (senza perdita, WebP, Basis), senza mip, array, texture piccole o create nel codice. `stats().not_streamed` elenca quelle rifiutate dal caricatore.
- Il motore tiene circa 126 MB di memoria di passaggio (di solito RAM), uguale nei due modi.
- Shader con `textureSize`, `texelFetch` o `textureLod`: `link_material` esclude da solo le loro texture. Materiali mai passati a `link_material` vanno controllati a mano; così anche `get_image()`.
- Una texture usata sia da un oggetto sia da un decal segue l'oggetto: se quello non si vede, il decal è sfocato. Va in `always_full`.
- `exclude` su texture già caricate e `uninstall()` leggono tutto subito: bloccano.
- La prima volta scrive le copie ridotte in `user://mip_tails` e non cancella mai quelle vecchie.
- Il livello necessario qui è calcolato da `simple_need.gd`, solo per pareti piane. Il disco è simulato: il tempo vero di lettura va misurato sul PC. Pacchetto esportato (`.pck`) non provato con questo streamer.
- `cover` e `stats` percorrono tutte le texture: `cover` a ogni giro, non a ogni fotogramma.
- Le misure qui sopra sono di prima delle ultime correzioni. Dopo è stato rifatto solo un tratto di 9 m a 9 m/s (nessuna texture in debito alla fine) e il tempo delle decisioni (0,06 ms con 42 texture, 0,4 con 200, 2,2 con 1000).
- Il caricatore resta nella lista del motore anche dopo `uninstall()`: spento, lascia passare tutto. Toglierlo mentre altri thread caricano faceva perdere texture. Caso non coperto: `uninstall()` mentre un `load` con `CACHE_MODE_REPLACE` è in corso su un altro thread.
- Alla chiusura del gioco le texture non tornano a piena risoluzione, per non far aspettare.
- Problemi trovati e corretti: texture liberata durante un caricamento mai dimenticata; gruppi di mappe persi dopo il primo scambio; un file illeggibile ritentato per sempre; nella demo le foto usavano la posa del fotogramma prima.
