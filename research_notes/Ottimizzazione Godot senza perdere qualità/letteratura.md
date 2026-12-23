# Tecniche di ottimizzazione real-time applicabili a Godot 4.7 senza perdita visiva

Data: 2026-12-23. Target: GTX 1660 Super 6 GB, 1080p, 60 fps (16.7 ms), Godot 4.7 Forward+.
Legenda: [V] verificato su fonte letta; [N] non verificato (esiste la fonte ma il contenuto non è stato letto, o affermazione non confermata); [I] inferenza.

Nota di metodo: il corpo di diverse pagine della documentazione Godot (occlusion culling, visibility ranges, optimizing 3D performance, pipeline compilations) non è stato letto perché la fetch ha restituito solo la navigazione. Per quelle pagine ho registrato solo l'esistenza e il titolo. Le stime di effort per Godot sono quindi [I] salvo dove indicato.

## 1. Vincoli di classificazione

- "Lossless" qui significa: pixel identici rispetto alla pipeline attuale (stesso output, stessi LOD, stessa risoluzione delle texture).
- Tecniche che cambiano geometria per distanza (LOD, impostor, HLOD, simplification) o texture a risoluzione inferiore sono **lossy**. Vanno in sezione 4 come "richiede approvazione", come richiesto da Valerio.
- Le tecniche di ordinamento e culling esatto (frustum, occlusione conservativa con modelli identici) sono lossless per costruzione, purché il culling sia conservativo.

## 2. Tecniche lossless (candidate senza perdita di qualità)

### 2.1 Ottimizzazione della mesh per GPU: cache dei vertici, overdraw, fetch dei vertici
- Cosa fa: riordina i triangoli per localita della cache dei vertici (`meshopt_optimizeVertexCache`), riduce l'overdraw (`meshopt_optimizeOverdraw`, con soglia che limita il sacrificio della cache) e riordina i vertici per il fetch (`meshopt_optimizeVertexFetch`). [V]
- Lossless: il README dichiara che questi algoritmi "non influenzano l'aspetto visivo", con eccezione della quantizzazione. [V] Fonte: https://github.com/zeux/meshoptimizer (letto 2026-12-08 in cache)
- Problema risolto: tempo GPU del vertex stage e overdraw nel pixel stage; riduce la dimensione di import se si usa la compressione glTF `EXT_meshopt_compression` / `KHR_meshopt_compression`. [V]
- Effort in Godot 4.7: basso-medio. Si applica nella pipeline Blender -> glTF (gltfpack è un CLI). [V gltfpack esiste; INTEGRAZIONE in Godot: N]. Verificare se il decoder meshopt è supportato dall'importer glTF di Godot 4.7: [N].
- Implementazione Godot esistente: non verificato. Gli strumenti sono nel repo del progetto zeux/meshoptimizer; per Godot non ho trovato un plugin verificato [N].
- Nota: `meshopt_optimizeOverdraw` può aggiungere costo nel vertex stage su GPU tile-based (il README lo segnala) - la 1660 Super è immediate mode, quindi non è un problema [I].

### 2.2 Culling di istanze piccole per angolo solido (time-sliced)
- Cosa fa: nel sistema di ray tracing di Assassin's Creed Shadows, le istanze vengono aggiunte/rimosse in base alla camera e le istanze il cui angolo solido scende sotto una soglia vengono rimosse, con culling a time-slice che completa "in meno di un secondo" per l'intera scena. [V] Slide 34.
- Lossless? Lossless fino alla soglia: la soglia è scelta in modo che l'oggetto sia sotto la soglia di visibilita. Lo slide non quantifica il rischio di pop-in; quindi il "lossless" dipende dalla soglia: va verificato con screenshot. [I]
- Problema risolto: CPU frame time e numero di istanze in scena (Eight Vales, Pianure).
- Effort Godot: GDScript o C# con MultiMesh/instance pooling, qualche giorno [I]. Il principio (culling per angolo solido) si applica anche a rasterizzazione; lo slide è RT-specifico [I].
- Fonte: https://www.advances.realtimerendering.com/s2025/content/Advances%202025%20-%20Raytracing%20the%20world%20of%20Assassin's%20Creed%20Shadows.pdf (SIGGRAPH 2025, Advances in Real-Time Rendering in Games; Ubisoft, Leblanc e Conte).

### 2.3 Occlusion culling (conservativo)
- Esiste la documentazione Godot "Occlusion culling" (`OccluderInstance3D`, baking). [V esistenza: https://docs.godotengine.org/en/latest/tutorials/3d/occlusion_culling.html; corpo letto: N]
- Lossless se il culling è conservativo (nessun oggetto visibile viene scartato). Il rischio di perdita è nei volumi occluder mal posizionati. [I]
- Problema risolto: draw calls e CPU frame time in aree dense (Eight Vales gorge, villaggi).
- Effort Godot: 2-6 ore di setup con occluder manuali [I]. Il documento Godot elenca "vantaggi e pitfalls" [N, non letto].
- Fonte: docs Godot, versione 4.x, ricerca tramite motore di ricerca. [V esistenza]

### 2.4 Shader pipeline precompilation (riduzione hitch)
- Cosa fa: Godot documenta "Reducing stutter from shader (pipeline) compilations" e la compilazione pipeline come operazione costosa richiesta per disegnare contenuto GPU. [V esistenza nella 4.7 docs; corpo: N]
- Lossless: sì (nessun cambio di render; cambia solo quando il costo viene pagato). [I]
- Problema risolto: shader hitch al primo uso di materiali (Eight Vales, Pianure).
- Effort Godot: basso, configurazione e pre-warm dei materiali in una scena di caricamento. [N - la procedura esatta non è stata letta]
- Fonte: https://docs.godotengine.org/en/4.7/tutorials/performance/pipeline_compilations.html [V esistenza]

### 2.5 Culling da frustum e riduzione delle chiamate: MultiMesh e batching
- Godot applica frustum culling automatico; la pagina "Optimizing 3D performance" lo dichiara (frase letta: "works well for games that take place in a small area" - parziale). [V frase; corpo: N]
- MultiMesh / GPU instancing riduce i draw call per oggetti uguali (vegetazione). [N - non verificato nel corpo della doc]
- Effort Godot: basso (MultiMeshInstance3D). Lossless se il materiale e la trasformazione sono identici.
- Fonte: https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html [V esistenza]

### 2.6 Visibility ranges con fade mode (solo se pixel-identico)
- La doc Godot 4.7 "Visibility ranges (HLOD)" esiste e descrive i visibility ranges come strumento per "large, complex 3D scenes" insieme a LOD mesh e occlusion culling. [V esistenza; corpo: N]
- Non è lossless per natura: un oggetto cambia rappresentazione a una distanza. Con fade mode dithered il pop è ridotto ma il pixel non è identico. Richiede approvazione (vedi sezione 4) [I].

## 3. Riferimenti letti per l'ambito open world e vegetazione

- **GodotFest 2025, Karl Bittner, "Plants, Polygons and Pixels: Large-Scale Vegetation Rendering in Godot"** (2025-11-11, CC BY 4.0). Tecniche menzionate: pipeline di asset per erba e alberi (EZTree, Blender), billboard da fotografie, scatter su dati geografici reali, shading per approssimare il fogliame a distanza, LOD e impostor per mondi aperti. [V] Nessun codice o repo pubblicato; nessun dato di performance. Fonte: https://media.ccc.de/v/godotfest2025-plants-polygons-and-pixels-large-scale-vegetation-rendering-in-godot . Questo è il riferimento più diretto per Godot ma è un talk, non un paper.
- **SIGGRAPH 2025, Advances in Real-Time Rendering in Games** (indice: https://advances.realtimerendering.com/s2025/ ). Le talk con fonte letta sono AC Shadows (sez. 2.2) e le altre elencate nelle notizie: "Fast as Hell: idTech8 GI" (Sousa, id Software, PDF https://advances.realtimerendering.com/s2025/content/SOUSA_SIGGRAPH_2025_Final.pdf ), "Stochastic Tile-Based Lighting in HypeHype" (https://advances.realtimerendering.com/s2025/content/s2025_stb_lighting_v1.1_notes.pdf ), "MegaLights" (Epic, https://advances.realtimerendering.com/s2025/content/MegaLights_Stochastic_Direct_Lighting_2025.pdf ). Solo AC Shadows è stato letto nel PDF; gli altri sono [N] per il contenuto (solo abstract). MegaLights e idTech8 GI sono pensati per hardware di fascia alta o console: non applicabili direttamente alla 1660 Super [I].
- **Godot 4.7 release page** (https://godotengine.org/releases/4.7/): nuove feature visibili: AreaLight3D; environment uniform buffer per pass (speedup dichiarato); miglioramenti clearcoat; subsampled images per foveated rendering in Mobile (solo XR); nearest-neighbor scaling dei viewport; HDR output. [V] Non compaiono nella parte letta occlusion, LOD, HLOD, texture streaming o pipeline cache; la pagina è stata troncata. [N per le sezioni mancanti]. Rilevanza per noi: la voce "unique environment uniform buffer per pass" può ridurre il costo CPU; da verificare in profiler [I].
- **Real-Time Rendering, 4th ed., Akenine-Möller, Haines, Hoffman** (Routledge, ISBN 9781138627000): i capitoli su LOD, impostor e culling esistono nell'edizione; il contenuto non è stato letto [N]. Vedere Routledge: https://www.routledge.com/Real-Time-Rendering/Fourth-Edition/p/book/9781138627000

## 4. Tecniche LOSSY: richiede approvazione (non applicare senza OK di Valerio)

Queste tecniche sono quelle che, per la regola "parità di dettagli", vanno proposte solo con approvazione esplicita:

1. **Mesh LOD (simplification)**: `meshopt_simplify` riduce i triangoli con `target_error` (es. 1e-2 = errore sotto l'1% delle dimensioni). [V] Visibile a distanza.
2. **Impostor / billboard**: sostituisce la geometria con un quad texturato a distanza (presente nel talk GodotFest). [V talk] Visibile a distanza e con cambi di illuminazione.
3. **HLOD e visibility ranges con fade**: [V esistenza doc] cambia rappresentazione per distanza.
4. **Riduzione della risoluzione delle texture a distanza / streaming**: non trattato nelle fonti lette per Godot 4.7 [N]. Il problema VRAM a Stillmere va risolto prima con compressione (BC7/ASTC lossy) e downscale: entrambe lossy.
5. **Quantizzazione della geometria**: unica eccezione lossy nel gruppo meshoptimizer. [V]
6. **Alpha-test semplificato per il fogliame (opaque approx)**: nello slide AC Shadows è scelto come soluzione con costo 60% del riferimento. [V] Lossy.
7. **Shadow LOD / riduzione della distanza ombre**: nessuna fonte letta; [N].

## 5. Problemi nostri e tecniche mappate

| Problema | Tecniche lossless candidate | Stato verificazione |
|---|---|---|
| VRAM piena a Stillmere (texture) | Nessuna lossless proposta da fonti lette; controllare mipmap e formato di compressione | [N] |
| Draw call e hitch a Eight Vales / Pianure | MultiMesh, occlusion culling conservativo, culling per angolo solido, pipeline cache | [V] esistenza; [I] per la resa |
| Gorge Eight Vales a 16.9 ms | Culling conservativo, ordinamento mesh (meshopt), riduzione overdraw; profiler per capire se CPU o GPU | [I] |
| Shader hitch | Pipeline cache / precompile | [V] esistenza; procedura [N] |
| Pop-in | Nessuna lossless: il pop-in è intrinseco alle tecniche di distanza | Richiede approvazione |

## 6. Gap e cosa non ho potuto verificare

- Il corpo della documentazione Godot 4.7 (occlusion culling, visibility ranges, optimizing 3D performance, pipeline compilations) non è stato letto: la fetch restituiva solo navigazione. Serve una nuova lettura con ricerca dentro la pagina o consultazione manuale.
- Non ho trovato una fonte verificata che confronti visivamente occlusion culling o culling conservativo in Godot.
- Non ho verificato se Godot 4.7 importa meshopt in modo nativo.
- Non ho trovato paper I3D, HPG o JCGT su culling o LOD con dati su GTX 1660 o equivalenti. La ricerca non è stata estesa a questi venue per il budget della sessione.
- GPU Gems / GPU Zen: non cercati in questa sessione; da fare in una seconda passata.
- GDC talk su shader pipeline precompilation, open world streaming e HLOD: non verificati.

## 7. Prossimi passi proposti

1. Passata 2: leggere le pagine Godot 4.7 complete (occlusion, visibility ranges, pipeline compilations) con fetch a offset successivi (offset 100000).
2. Passata 2: cercare GDC talk su "pipeline compilation" e "HLOD" e i paper JCGT/HPG su culling conservativo e impostor.
3. Profilare Eight Vales e Pianure con il profiler Godot per separare CPU da GPU prima di scegliere tra culling e meshopt.
4. Le tecniche in sezione 4 vanno presentate a Valerio con confronto visivo (screenshot prima/dopo) prima di qualunque applicazione.
