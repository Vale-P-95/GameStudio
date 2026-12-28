# Ottimizzazione Godot 4.7 per GTX 1660 Super, 1080p/60 (Terrain3D, ombre, vegetazione, outline)

Per: sessioni Prototipo e Stillmere (Level design). Non modifica `design/levels/stillmere/stillmere-level-design.md` §5.3/§5.5: ne è il complemento. Traguardo dal 28/12/2026: 16,7 ms a 2560 × 1440 (D-086). Budget di riferimento, scelto per 1080p: §5.5 (frame 16,6 ms, GPU 13 / CPU 8, ≤1,5 M tri, ≤1000 draw call, VRAM ≤4,5 GB) e misure shader in `design/art/art-direction.md` §11.

## 0. Cosa è verificato e cosa no
Fonti lette (Verifica delle fonti): doc Godot "Optimizing 3D performance" (testo sorgente 4.4, stesso contenuto delle versioni 4.5-4.8 indicizzate) e doc Terrain3D `performance`, `instancer`, `collision`, `tips` (pagine "latest", che descrivono la **1.2.0**).

| Punto | Stato |
|---|---|
| Istanziazione automatica in Forward+ di mesh con stessa mesh+materiale (opaco o alpha-test); alpha-blend no | Verificato (doc Godot) |
| Visibility range / mesh LOD automatico / distance fade come strumenti LOD | Verificato (doc Godot); valori numerici NON indicati dalla doc |
| Occlusion: nodi occluder, depth prepass attivo in Forward+ | Verificato |
| Terrain3D: collisione Dynamic/Game predefinita e più veloce; Full consuma molta memoria | Verificato |
| Terrain3D instancer: celle 32×32 m, un MultiMesh per cella, max consigliato 4 LOD, `last_shadow_lod`, `shadow_impostor`, niente collisione | Verificato (doc 1.2.0) |
| Terrain3D: texture 1k-2k ok, VRAM Compressed + mipmap, anisotropico off su HW modesto, Cast Shadows off se si può | Verificato |
| **Il repo ha Terrain3D 1.1.0** (`addons/terrain_3d`), le doc lette sono 1.2.0 | Da controllare: nomi proprietà possono differire; leggere la doc 1.1 o aggiornare l'addon con una prova |
| Pagine Godot visibility_ranges, mesh_lod, occlusion_culling, MultiMesh: **non leggibili** da qui (restituivano solo la navigazione) | Non verificato: i valori sotto marcati "da misurare" sono ipotesi |
| Tempi di ms su GTX 1660 Super | Nessuna misura nuova: usa le misure di art-direction §11; il resto va misurato (§7) |

Nota: nessun numero sotto è una garanzia di fps. Sono punti di partenza da validare con il profiler.

## 1. Impostazioni progetto consigliate (punto di partenza)
- Renderer Forward+ (D-009, ADR 0001). Il batching automatico delle istanze funziona solo qui, quindi **stesso materiale tra molte mesh** è il primo risparmio.
- Risoluzione 1920×1080. Se sotto 55 fps: FSR 2.2 Quality (come da §5.5), prima di toccare altro. Il Screen Space Scaling di Godot è `scaling_3d_mode`/`scaling_3d_scale` (da misurare in progetto).
- MSAA 3D off o 2x al massimo; usare TAA o FXAA (da misurare, impatto sull'outline).
- Ombre: una DirectionalLight3D, 3 cascate (split 2), `directional_shadow_max_distance` 150 m (§5.5), atlas ombre 4096 (da misurare), niente ombre su luci omni/spot, luci spot/omni Static dove la mesh è baked (doc Godot: direzionale Dynamic, omni e spot Static è un buon compromesso).
- Niente SDFGI, niente SSR, SSAO a bassa qualità, nebbia volumetrica off per default (§5.5). Nebbia di profondità semplice dell'Environment va bene.
- Texture: importa con VRAM Compressed (BPTC/DXT su desktop) e mipmap sempre attivi. Anisotropico 4x al massimo, o 2x se serve margine (da misurare).
- Shader: warm-up in caricamento (non compilare durante il gioco). Cambiare il numero di DirectionalLight3D visibili può ricompilare lo shader del terreno (doc Terrain3D): una sola luce direzionale fissa.

## 2. Terrain3D
Configurazione prevista in §5.3: regioni 256 m, vertex_spacing 1,0, 6×6 regioni, 12 layer texture 1024².
- **Regione 256 m basta**; la doc dice che non serve 1024 m. Rimuovi le regioni vuote (acqua profonda o bordo) invece di lasciarle.
- **Mesh Size e Mesh LODs** del clipmap: ridurli abbassa i vertici. La doc non dà numeri: parti dai default, guarda il wireframe e riduci fino al primo artefatto visibile alla distanza di gioco. Aumentare `Vertex Spacing` riduce poligoni ma è scelta estetica e va decisa **prima** di scolpire.
- **Cast Shadows del terreno**: la doc consiglia di spegnerlo se l'illuminazione lo consente. Il terreno riceve ombre comunque. Prova: spento, poi confronta lo screenshot.
- **Collisione**: lascia `Dynamic / Game` (predefinita, solo attorno alla camera, senza nodi). Evitare `Full` (memoria alta); in editor `Dynamic / Editor` solo quando serve vedere le forme.
- **Texture del terreno**: 12 layer a 1024² sono nei limiti consigliati (1k-2k); non salire a 4k. Riusa le stesse texture per altre zone con variazione colore.
- **Color map**: se non la modifichi a runtime, comprimila (`Regions/Advanced/Color Compress Mode`). Evita `Renderer/Cull Margin` (costa CPU).
- **Shader**: gli shader `lightweight` e `minimum` in `extras/shaders` dell'addon sono una base se il materiale terreno costa troppo (ma verifica che non tolgano lo stile "libro illustrato", D-026). Evita if annidati negli shader (doc `tips`: a volte calcolare sempre è più veloce).
- **Frustum culling**: il terreno è fatto di più mesh; con camera bassa a terra metà può venire scartata. Non serve fare altro.

## 3. Vegetazione (canneti, erba, alberi)
Regole dalla doc dell'instancer di Terrain3D (1.2.0):
- Usa l'**instancer integrato**, non uno scatter esterno per i MultiMesh. Un MultiMesh per cella da 32 m: frustum e occlusion culling agiscono per cella; **nessun culling per singola istanza**.
- **Max 4 LOD per asset** (un nodo MultiMesh per tipo di mesh e per cella usata). Distanze dei LOD predefinite ogni 32 m, modificabili; il cambio LOD avviene per cella, quindi LOD molto diversi producono pop-in: tieni silhouette simili e usa l'ultimo LOD come billboard/impostor (come §5.5: impostor oltre 60 m, visibilità 150 m).
- Ombre: `last_shadow_lod` per fermare le ombre a distanza (consiglio: solo LOD0 e LOD1 proiettano ombre) e `shadow_impostor` per usare una mesh più semplice per l'ombra.
- Usa **ciuffi/card** al posto di fili singoli, riduci i vertici, e abbassa la distanza di vista degli ultimi LOD.
- Materiale **alpha scissor** (non alpha blend: niente batching e disegno da dietro a davanti). Max 2 strati di canneto sovrapposti per limitare overdraw (§5.5).
- Limiti da conoscere: una sola mesh per MultiMesh (unire tronco e foglie in una mesh), un solo materiale override, **nessuna collisione** sui MultiMesh (usare collider separati per pochi alberi grandi), trasformazioni del nodo ignorate (applicare la scala in Blender: pos 0, rot 0, scala 1), nessuna protezione dall'esaurimento VRAM.
- Vento e interazione con Wren: shader da scrivere (non forniti). Tieni il vento nel vertex shader, a basso costo.
- Alberi grandi con tante foglie: ombre molto costose (doc). Per i cedri di Cedar Deep limita le ombre al LOD0 e usa shadow impostor.

## 4. LOD, visibility range, occlusion
- **Mesh LOD automatico** all'importazione glTF (Godot genera i LOD): utile per props e creature; per la vegetazione dell'instancer funziona (doc). Il valore soglia sta nelle impostazioni del Viewport (`mesh_lod_threshold`): non verificato qui, da misurare.
- **Visibility range** (begin/end, con margine e fade) per HLOD di edifici, rovine e props lontani: sostituisci un gruppo di mesh con una mesh unita o con impostor. Per le particelle (nebbia, insetti) imposta il range per spegnerle oltre 40-60 m (valori da misurare).
- **Distance Fade** per luci e decal.
- **Occlusion culling**: nelle Stillmere aperte serve poco (doc: spesso serve aggiungere muri per avere occlusione). Usalo per l'interno della miniera e per la sala di Cedar Deep; **non spostare mai gli OccluderInstance3D a runtime** (ricostruzione BVH sulla CPU, stutter), e bakeli nella scena.
- Meshes animate (creature): riduci il numero di poligoni dei modelli animati, abbassa la frequenza di animazione per quelle lontane o fuori vista con `VisibleOnScreenEnabler3D`/`Notifier3D`. IA e fisica spente per le creature fuori dalla zona attiva.
- Streaming: `ResourceLoader.load_threaded_request` e `call_deferred` per aggiungere i nodi, come in §5.5. I mondi grandi a tile caricate on demand sono anche il consiglio ufficiale.

## 5. Shader di outline e carta (stile)
Misure già fatte (art-direction §11, GTX 1660 Super): grana carta ≈0,65 ms, budget stile 1,5 ms.
- **Outline hull invertito**: raddoppia i triangoli degli oggetti con outline. Applicalo a Wren, creature e props chiave, **non** a vegetazione e terreno (usano macchia di colore e bordo nello shader). Taglia il contorno oltre 40-50 m con visibility range (da misurare).
- Sostituisci due rumori procedurali con **una sola lettura di texture di rumore** (suggerimento già in §11): meno ALU.
- (Rimosso il 22/12/2026, D-050: nessun post-process di carta.) Era: post-process `paper_post` a schermo intero: un solo passaggio, niente blur multipli. Con FSR attivo, applica il post dopo l'upscale (verifica l'ordine in progetto).
- Evita trasparenze sovrapposte (billboard in alpha blend saturano il fill rate, doc Godot).

## 6. Acqua e atmosfera
- Un solo mesh acqua a chunk con LOD, **senza rifrazione** (§5.5); riflessione solo a cubemap/probe statico, niente SSR.
- Luci puntiformi: ≤12, senza ombre. Lucciole e luci di creature con visibility range corto o Distance Fade.
- Particelle GPU, con `lifetime` breve e `visibility_aabb` stretto.

## 7. Come misurare (obbligatorio prima di dire "ok")
Procedura (skill `performance-optimization`, `perf-profile`): 1) capire se si è CPU-bound o GPU-bound (Monitor e Profiler di Godot, Visual Profiler); 2) correggere il fattore più grande; 3) rimisurare; 4) conservare gli screenshot e i numeri in `production/qa/evidence/` (regola "una verifica del parser non è una esecuzione").
- Percorso di test fisso: partenza al molo → canneto fitto → arena del Sink → ritorno, 3 min, a 1080p, FSR off e on.
- Monitor da annotare: frame time medio e p99, draw call, tri, VRAM, memoria texture, tempo CPU di `_process`/fisica.
- Se un valore supera §5.5, si taglia in questo ordine: ombre vegetazione (`last_shadow_lod`) → distanza canneti → LOD terreno → outline lontano → FSR.
- Un controllo con le impostazioni a "fascia bassa" (ombre ridotte, 50% vegetazione) deve restare ≥50 fps: serve a sapere dove sta il margine.

## 8. Checklist per Prototipo e Stillmere
1. Verificare la versione Terrain3D (1.1.0 nel repo vs doc 1.2.0) e i nomi delle proprietà.
2. Un solo materiale per famiglia di props (batching Forward+).
3. Vegetazione: max 4 LOD, ultimo billboard, `last_shadow_lod`, alpha scissor.
4. Collisione terreno `Dynamic / Game`; collisione separata solo per alberi grandi.
5. Una DirectionalLight3D, 3 cascate, 150 m; luci omni/spot senza ombre.
6. Outline hull solo su personaggi, creature e props chiave.
7. Texture VRAM Compressed con mipmap; terreno 1k.
8. Misurare con il percorso di test e salvare gli screenshot in `production/qa/evidence/`.

## 9. Da decidere (non decido io)
- Se il Prototipo vuole aggiornare Terrain3D a 1.2.0 (nuove pagine di performance) o restare su 1.1.0: decisione di Prototipo/Level design.

Skill usate: `performance-optimization`, `godot-genre-open-world`, `godot-3d-essentials`, `godot-shaders`, `verifica-fonti`.
