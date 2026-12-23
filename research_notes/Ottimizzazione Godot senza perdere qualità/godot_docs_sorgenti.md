# Godot 4.x: documentazione ufficiale per l'ottimizzazione (fonti RST)

Data di riferimento: 23/12/2026. Repository sorgente: `godotengine/godot-docs`.

## Metodo e provenienza

- **Branch usato: `4.7`**, commit di testa al momento del download: `9adca4c1c72917bfe1b7be3108abed5ce26696a6` (ottenuto con `git ls-remote`). Il branch `master` esiste (commit `a272665d44635ec24da0d73835198b3273c58053`) ma non è stato usato come fonte principale: i file sono quelli del ramo che corrisponde a Godot 4.7.2 (la versione del progetto).
- Base URL: `https://raw.githubusercontent.com/godotengine/godot-docs/4.7/<percorso>`.
- Tutti i file sono stati letti come sorgente RST. Non è stato usato il sito renderizzato.
- Tag: **[V]** = letto nel sorgente RST (percorso indicato); **[N]** = il file o la sezione richiesta non esiste in quella forma; **[G]** = gap, informazione non trovata nelle fonti.
- Le pagine dove il sorgente dice `:article_outdated: True` sono segnalate nel testo.
- Dove il sorgente non indica una versione di introduzione per una proprietà, lo scrivo esplicitamente. Non ho inferito versioni.

### Discrepanze tra nome richiesto e percorso reale [N]

| Richiesto | Percorso reale nel branch 4.7 |
|---|---|
| `tutorials/performance/background_loading.rst` | [N] → `tutorials/io/background_loading.rst` [V] |
| `tutorials/3d/using_multimesh.rst` | [N] → `tutorials/performance/using_multimesh.rst` [V] (outdated) e `tutorials/3d/using_multi_mesh_instance.rst` [V] (outdated) |
| `tutorials/performance/the_profiler/` | [N]. Le monitor del profiler sono nella classe `classes/class_performance.rst` [V] |
| `tutorials/performance/vertex_animation/` | [V] esiste come cartella (`index.rst`, `animating_thousands_of_fish.rst`, `controlling_thousands_of_fish.rst`) |
| Release notes 4.7 | [G]. Non esiste `about/release_notes.rst` nel branch 4.7 [N]. Non ho trovato il sorgente della pagina di release sul sito. Come surrogato ho usato le **guide di upgrade 4.5, 4.6, 4.7** (`tutorials/migrating/upgrading_to_godot_4.x.rst`) [V] |

---

## 1. Luci e ombre

Fonte: `tutorials/3d/lights_and_shadows.rst` [V], branch 4.7. Riferimento: Godot 4.7.

### Limiti di luci (Forward+ / Mobile / Compatibility)

- Forward+: "default limit of 512 *clustered elements*" nella camera. Impostazione: `Rendering > Limits > Cluster Builder > Max Clustered Elements` [V]. Costo: non dichiarato come costo diretto; il limite è aumentabile.
- Mobile: "8 OmniLights + 8 SpotLights per mesh resource", "256 OmniLights + 256 SpotLights" per vista; limiti **non modificabili** [V].
- Compatibility: 8+8 per mesh, aumentabili con `Max Renderable Elements` e `Max Lights per Object` in `Rendering > Limits > OpenGL`, "at the cost of performance and longer shader compilation times" [V]. Qui l'aumento è un costo, non una perdita di qualità.
- DirectionalLight: fino a 8 visibili. Ogni directional con ombre **riduce la risoluzione effettiva** delle altre, perché l'atlas direzionale è condiviso [V].
- Se si supera il limite le luci fanno "popping". Rimedi citati: `Distance Fade` ("improving performance"), dividere le mesh, lightmap baked con bake mode **Static** ("much faster to render") [V].
- **Lossy**: sì per il popping (fallisce la luce). Il limite Forward+ si può alzare senza perdita visiva, con costo.

### Distance Fade (LOD per luci e ombre)

- Proprietà su Light3D (`classes/class_light3d.rst` [V]): `distance_fade_enabled` = `false`; `distance_fade_begin` = `40.0`; `distance_fade_shadow` = `50.0`; `distance_fade_length` = `10.0`.
- "The light will fade out over Begin + Length, after which it will be culled and not sent to the shader at all" [V]. Costo: riduce il numero di luci attive.
- **Lossy**: sì, la luce sparisce a distanza. È un LOD: cambia l'output, ma su luci lontane.

### Blur, filtro, profondità

- `shadow_blur` default `1.0` [V class_light3d]. "Multiplies the shadow blur radius" [V]. Aumentarlo rende le ombre più morbide e più stabili nel tempo per oggetti in movimento; lo svantaggio dichiarato è che "it will make" le ombre meno nitide (frase nel sorgente tagliata). **Lossy**: sì (cambia la forma dell'ombra).
- Filtro ombre (`Soft Low` è il default): "a good balance between performance and quality". `Soft Very Low` riduce il blur automaticamente; `Soft High`/`Soft Ultra` lo aumentano [V]. **Lossy**: sì. Il filtro più basso produce dithering visibile, che TAA/FSR2/FXAA o `Soft Medium` nascondono [V].
- **16 bit** (default): "performs better without a noticeable difference". **32 bit**: "less artifacting in large scenes", ma "can have a significant performance cost" [V]. Passare a 32 bit non è un miglioramento di qualità per l'occhio medio.
- `shadow_bias` default `0.1`, `shadow_normal_bias` default `2.0` [V class_light3d]. Il sorgente dice che aumentare la Normal Bias è preferibile a quella Bias, che causa "peter-panning" [V]. Non è costo, è correzione: **cambia** la posizione dell'ombra di qualche centimetro.
- `shadow_opacity` default `1.0`. "Values lower than 1.0 ... can be used to fake global illumination at a low performance cost" [V class_renderingserver].

### Directional light (sole)

- `directional_shadow_mode` default `2` (PSSM a 4 split) [V class_directionallight3d]. "In scenarios where an object is large enough to appear in all four splits ... such an object will be rendered five times in total" [V]. Costo: draw call aggiuntive per oggetti grandi.
- `directional_shadow_max_distance` default `100.0`. "Lower maximum distance will result in better-looking shadows and better performance" [V]. **Lossy**: sì, le ombre finiscono prima. Nota: il sorgente dice anche di non alzarlo oltre la scena.
- `directional_shadow_fade_start` default `0.8` [V].
- `directional_shadow_split_1` = `0.1`, `_split_2` = `0.2`, `_split_3` = `0.5` [V]. "Each split distance is controlled relative to the camera far" [V].
- `directional_shadow_blend_splits` default `false`: "sacrifices detail and performance in exchange for smoother transitions" [V]. Costo: più performance usate, più qualità nelle transizioni.
- `directional_shadow_pancake_size` default `20.0`; "Setting the size to 0 turns off the pancaking effect" [V class_directionallight3d]. Non è un costo ma un fix di ombre mancanti.
- Angular Distance: `light_angular_distance` default `0.0`. Con valori > 0 le ombre diventano morbide (PCSS). Costo: "This kind of shadow is expensive" [V].
- Il sorgente indica che la qualità delle ombre direzionali "can be changed at runtime by calling the appropriate RenderingServer methods" [V].

### Ombre omni, spot, area

- Omni: `omni_shadow_mode` default `1` (cubemap) [V class_omnilight3d]. Dual paraboloid "usually enough", "may not make a difference in performance" [V]. Il pipeline doc dice che la modalità cubemap è il default [V tutorials/performance/pipeline_compilations.rst]. Cubemap: "Slower but better quality" [V class_renderingserver].
- Spot: "Rendering spot shadow maps is significantly faster compared to omni lights, as only one shadow texture needs to be rendered" [V]. Angoli > 89° perdono le ombre [V]. Costo basso.
- **Area light**: "the most expensive to render in real-time" [V]. Nel Forward+: "as soon as one area light is visible in the view frustum, it incurs an additional performance cost on **all** rendered objects in the scene" [V]. In Mobile e Compatibility il costo è solo sugli oggetti raggiunti [V]. Costo e raccomandazione: solo cinematiche o hardware di fascia alta [V].

### Shadow atlas (luci omni/spot/area)

- Impostazione: `Rendering > Lights And Shadows > Positional Shadow` (advanced) [V].
- Dimensione: "the default value of 4096 or decreased to 2048 for low-end GPUs" [V]. "Sharper shadows are not always more realistic" [V]. **Lossy**: sì (risoluzione ombre). Costo: "significant performance cost".
- Quadranti: default di suddivisione "4 + 4 + 16 + 64" = 88 ombre nel frustum [V]. Più ombre per quadrante: più luci con ombra, ombre a risoluzione inferiore. **Lossy**: sì.
- Il sorgente indica che le qualità delle ombre posizionali si cambiano a runtime sul root `Viewport` [V].

### PCSS e costo

- "PCSS ... comes at a high performance cost, especially for directional lights" [V].
- Raccomandazioni: poche luci PCSS alla volta; offrire un'opzione per disattivarle. Per disattivare: `light_angular_distance = 0.0` (directional) o `light_size = 0.0` (omni/spot) [V]. Entrambi default `0.0` [V class_light3d].
- PCSS per omni/spot: Mobile e Forward+ supportano; per directional solo Forward+ [V renderers.rst].

### Projector

- `Rendering > Textures > Light Projectors > Filter`: "Nearest/Linear" senza mipmap, più veloce ma grana a distanza; "Nearest/Linear Mipmaps" più liscio ma sfuocato in obliquo; "Mipmaps Anisotropic" il più costoso e di qualità più alta [V].

### Bake Mode (lightmap)

- Per la performance: "set lights' bake mode to Static ... as this will skip real-time lighting on meshes that have baked lighting" [V optimizing_3d_performance.rst].
- Contro: "they can't cast shadows onto meshes with baked lighting", può sembrare piatto [V]. Consiglio del sorgente: Dynamic per la DirectionalLight, Static per la maggior parte di omni e spot [V].
- **Lossy**: sì (luce non dinamica sugli oggetti baked). Non riduce qualità visiva rispetto al baked, ma cambia il comportamento.

### Nuove o rinominate tra 4.5 e 4.7

- [G] Nessuna modifica di nome o default per le proprietà luci/ombre nelle upgrade guide 4.5, 4.6, 4.7 (ricerca per "shadow" nelle guide: nessuna voce pertinente) [V upgrade guides].

---

## 2. Visibility Ranges (HLOD / LOD manuale)

Fonti: `tutorials/3d/visibility_ranges.rst` [V], `classes/class_geometryinstance3d.rst` [V]. Riferimento: Godot 4.7.

### Proprietà (defaults da class_geometryinstance3d [V])

- `visibility_range_begin` = `0.0`, `visibility_range_begin_margin` = `0.0`, `visibility_range_end` = `0.0`, `visibility_range_end_margin` = `0.0`, `visibility_range_fade_mode` = `0` (DISABLED). "The default value of 0 is used to disable the range check" [V].
- Misurato dal **centro dell'AABB** dell'istanza [V].
- Funziona con qualsiasi `GeometryInstance3D`: MeshInstance3D, MultiMeshInstance3D, GPUParticles3D, CPUParticles3D, Label3D, Sprite3D, AnimatedSprite3D, CSGShape3D [V].

### Fade mode

- **DISABLED**: "Uses hysteresis to switch between LOD levels instantly"; "This is the fastest approach to manual LOD" [V class].
- **SELF**: alpha blend, "forces transparent rendering" durante la transizione → costo [V tutorial]. Nel class: "Only supported when using the Forward+ rendering method"; in Mobile e Compatibility agisce come DISABLED senza isteresi [V].
- **DEPENDENCIES**: alpha blend per HLOD con `visibility_parent`; stessa limitazione di renderer [V].
- Godot "currently only supports alpha-based fading"; il dithering si ottiene con due materiali (Distance Fade: Object Dither), con "higher performance" e "No visual glitches due to transparency sorting" ma con pattern di rumore visibile [V].

### Visibility Parent (HLOD)

- Un nodo figlio si nasconde quando il genitore è completamente visibile. Il genitore è un GeometryInstance3D [V].
- Nodi nascosti con `visible = false` non partecipano al dependency tree [V].

### Materiali più semplici a distanza

- Su LOD distanti si possono disattivare: Normal Map (soprattutto su mobile), Rim, Clearcoat, Anisotropy, Height, Subsurface Scattering, Back Lighting, Refraction, Proximity Fade [V].
- "Performance gains ... should be carefully measured", perché i materiali unici hanno costo proprio [V].
- **Lossy**: sì. Cambia l'aspetto a distanza. È un trade-off da misurare caso per caso.

### Lossy o no

- Tutti gli LOD sono **lossy** per definizione (cambiano la geometria o il materiale visibile). Possono essere non percepibili se la transizione è ben fatta. Il fade alpha è più costoso del hysteresis.
- Mesh LOD automatico (`doc_mesh_lod`) e visibility ranges possono convivere sullo stesso mesh [V].

### Nuove o rinominate tra 4.5 e 4.7

- [G] Nessuna voce pertinente nelle upgrade guide 4.5, 4.6, 4.7.

---

## 3. Occlusion culling

Fonte: `tutorials/3d/occlusion_culling.rst` [V]. Riferimento: Godot 4.7.

### Impostazioni e uso

- Project setting: `Rendering > Occlusion Culling > Use Occlusion Culling` (serve la modalità Advanced). "This project setting applies immediately" [V].
- Occluder: nodo `OccluderInstance3D`, pulsante "Bake Occluders". Baking: solo `MeshInstance3D` vengono considerati; "MultiMeshInstance3D, GPUParticles3D, CPUParticles3D and CSG nodes are **not** taken into account" [V]. Dal 4.4, i CSG sono considerati **se convertiti in MeshInstance3D** prima del baking [V].
- Bake > Cull Mask: esclude layer dal baking [V]. Bake > Simplification: più alto = meno CPU, ma "incorrect occlusion culling" possibile [V].
- Materiali trasparenti non entrano nel baking [V].
- Runtime: `get_tree().root.use_occlusion_culling = true` [V].
- Impostazioni avanzate: `Rendering > Occlusion Culling > BVH Build Quality` e `Occlusion Rays Per Thread` [V].
- Occludee: `Extra Cull Margin` "as low as possible (it should usually be 0.0)"; `Ignore Occlusion Culling` disattivato [V].

### Costi e caveat

- "Forward+ ... already performs a depth prepass" [V]. Il beneficio maggiore è sul Mobile, che non ha depth prepass [V].
- In Forward+ resta un beneficio "noticeable" in scene complesse; in scene con poche opportunità "may not be worth the added setup and CPU usage" [V].
- Spostare OccluderInstance3D durante il gioco costa: "BVH to be rebuilt" [V]. Per porte: nascondere l'occluder invece di muoverlo [V].
- Preferire forme primitive (`BoxOccluder3D`, ecc.) se un occluder si muove [V].
- Se la CPU è sovraccarica, aumentare Simplification e ricalcolare [V].

### Lossy o no

- Occlusion culling corretta è **non lossy**: non cambia l'immagine finale.
- Simplification troppo alta o occluder sbagliati producono **false negative** (oggetti nascosti che dovrebbero essere visibili) → errore visivo [V].

### Nuove o rinominate

- Nessuna voce 4.5-4.7 nelle upgrade guide [V]. La possibilità di includere CSG è dal 4.4 [V].

---

## 4. MultiMesh

Fonti: `tutorials/performance/using_multimesh.rst` [V, `:article_outdated: True`], `tutorials/3d/using_multi_mesh_instance.rst` [V, `:article_outdated: True`], `classes/class_multimeshinstance3d.rst` [V].

**Avviso**: entrambe le pagine tutorial sono marcate `:article_outdated: True`. Usare il contenuto con cautela e verificare sul codice.

### Costi

- MultiMesh: "a single draw primitive that can draw up to millions of objects in one go" [V].
- "The only drawback is that there is no screen or frustum culling possible for individual instances" → visibilità "all-or-none" per l'intero MultiMesh. Workaround: più MultiMesh per area, oppure un `custom_aabb` (visibility rect) [V].
- Consiglio: "using servers directly is the recommended optimization" per migliaia di oggetti da processare ogni frame. Per centinaia di migliaia o milioni, MultiMesh [V].
- `visible_instance_count`: si alloca il massimo e si cambia il numero visibile [V].
- Ordine di setup: impostare `transform_format` prima di `instance_count` [V code].
- Costo CPU: il tutorial dice che per gli oggetti con movimento per istanza "it is still difficult"; aggiornare il transform di migliaia di `MeshInstance3D` ogni frame è indicato come lento ("it'll still likely be slow", tutorial fish) [V]. [N] Il file della classe `MultiMeshInstance3D` non contiene una nota di costo: solo riferimenti a tutorial [V class_multimeshinstance3d.rst].

### Instancing automatico (Forward+)

- `tutorials/performance/optimizing_3d_performance.rst` [V]: "only implemented in the Forward+ renderer, not Mobile or Compatibility". I MeshInstance3D con stesso mesh e materiale vengono raggruppati. Il materiale deve essere opaco o alpha-tested (alpha scissor o alpha hash). Alpha blend e depth prepass non vengono instanziati [V].

### Animazione di migliaia di oggetti (vertex animation)

- `tutorials/performance/vertex_animation/animating_thousands_of_fish.rst` [V]: animazione in vertex shader, senza bones (che sono CPU). Formati dati colore/custom: `None`, `Byte`, `Float`. "Float is slower but more precise, Byte will take less memory and be faster, but you may see some visual artifacts" [V]. **Byte = lossy** (artefatti). Float = nessuna perdita.
- Il tutorial dice anche che aggiornare il transform per istanza ogni frame "will still likely be slow" [V].

### Lossy o no

- MultiMesh: non lossy (stesso mesh, stessa resa). Il `visible_instance_count` e il culling "all-or-none" non cambiano la resa dei visibili. Il `Byte` per color/custom è lossy.

---

## 5. Ottimizzazione 3D generale

Fonte: `tutorials/performance/optimizing_3d_performance.rst` [V]. Riferimento: Godot 4.x (testo senza versione esplicita).

- Frustum culling automatico. Occlusion culling con occluder, vedi sezione 3.
- Depth prepass "enabled by default in Godot when using the Forward+ or Compatibility rendering methods" [V].
- Trasparenze: "try to use as few transparent objects as possible" perché non si possono ordinare per materiale [V]. Separare le parti trasparenti in una propria surface [V].
- LOD: mesh LOD da import (`doc_mesh_lod`), visibility ranges, Distance Fade per decal e luci [V].
- Billboard e imposter: "you can use a single transparent quad to represent a tree at distance" [V].
- Animazione: VisibleOnScreenEnabler3D / VisibleOnScreenNotifier3D per fermare o rallentare animazioni fuori schermo [V].
- Large world: "Large World Coordinates" (`doc_large_world_coordinates`) o shift dell'origine [V].
- **Lossy**: LOD, billboard e pausa animazioni sì. Culling, instancing e MultiMesh no.

---

## 6. Caricamento in background

Fonte: `tutorials/io/background_loading.rst` [V] (percorso diverso da quello richiesto, vedi tabella sopra). Classe: `classes/class_resourceloader.rst` [V].

- `ResourceLoader.load_threaded_request(path, type_hint = "", use_sub_threads = false, cache_mode = 1)` [V class].
- `use_sub_threads`: "multiple threads will be used to load the resource, which makes loading faster, but may affect the main thread (and thus cause game slowdowns)" [V].
- `cache_mode` default `1` (CACHE_MODE_REUSE) [V class].
- `load_threaded_get_status(path, progress = [])`: "The recommended way ... call it during different frames (e.g., in Node._process())" [V].
- `load_threaded_get(path)`: "If this is called before the loading thread is done ... the calling thread will be blocked" [V].
- Nota: il tutorial indica di chiamare `load_threaded_request` in `_ready` e `load_threaded_get` solo quando serve [V].
- Il tutorial 4.x non parla di costi di memoria o di performance numerica [G].
- **Lossy**: no. Nessun effetto sulla resa.

---

## 7. Compilazione delle pipeline (stutter dello shader)

Fonte: `tutorials/performance/pipeline_compilations.rst` [V]. Riferimento: Godot 4.4 e successivi (testo esplicito).

- Vale per **Forward+ e Mobile**. Non per Compatibility ([V] "This page only applies to the Forward+ and Mobile renderers").
- Dal **4.4**: ubershader e precompilazione. "Starting in Godot 4.4, Godot will detect which pipelines are needed and precompile them at load-time" [V].
- Le pipeline si precompilano per mesh caricate al load time. I nodi aggiunti a scena durante il gioco possono ancora causare stutter [V].
- Funzioni che innescano ricompilazioni se attivate in gioco: "MSAA level", "Reflection Probes", "Separate Specular", "Motion Vectors" (TAA/FSR2), "Normal and Roughness" (SDFGI, VoxelGI, SSR, SSAO, SSIL), "Lightmaps", "VoxelGI", "SDFGI", "Multiview", "16/32-bit Shadows", "Omni Shadow Dual Paraboloid", "Omni Shadow Cubemap" [V].
- Consiglio: attivare queste feature in una scena di preparazione prima di caricare gli asset; anche fuori schermo, anche con `SubViewport` fuori finestra [V].
- Istanziare la scena dell'effetto almeno una volta (anche nascosta) precompila la pipeline [V].
- Monitor: `Performance.PIPELINE_COMPILATIONS_CANVAS`, `_MESH`, `_SURFACE`, `_DRAW`, `_SPECIALIZATION` [V class_performance]. "Surface" = stutter al primo frame in cui un oggetto entra in scena. "Draw" = caso non coperto, da segnalare [V].
- **Shader baker** (dal **4.5**): "bake shaders on export to improve initial startup time" [V]. "This will generally not resolve existing stutters" [V]. Abilitazione: `Shader Baker > Enabled` nel preset di export [V]. Piattaforme: Windows (Vulkan, D3D12), macOS (Vulkan, Metal), Linux e Android (solo Vulkan) [V].
- **Lossy**: no. Lo stutter non cambia la resa.

---

## 8. Server, RenderingServer e chiamate di lettura

Fonte: `tutorials/performance/using_servers.rst` [V] (non marcato outdated), `classes/class_renderingserver.rst` [V].

- "Performance is lower than when using simple APIs directly", "It is not possible to use multiple threads to control them", "More memory is needed" [V].
- Regola: "Try to **never** request any information from RenderingServer, PhysicsServer2D, or PhysicsServer3D by calling functions unless you know what you are doing" perché "will stall them and force them to process anything pending" [V].
- Nel tutorial non ci sono soglie numeriche di FPS o di costo [G].
- **Lossy**: no.

### Caveat di performance nel RenderingServer (solo dove scritto)

- MSAA: 2 campioni "moderate impact", 4 "high impact", 8 "very high impact. Likely unsupported on low-end" [V].
- SMAA: "slightly higher performance cost" rispetto a FXAA [V].
- Tonemapper: AgX "The slowest tonemapping option" [V]. (ACES e Filmic non hanno questa dicitura nel passo letto.)
- SSR roughness: "High quality of roughness filter ... is the slowest option" [V].
- SSAO quality Ultra: "Uses the adaptive target setting" [V].
- DOF: il circolare "slowest", "only for cutscenes" [V].
- Shadow opacity < 1.0: "fake global illumination at a low performance cost" [V].
- Filtri per luci proiettate e decal: "roughly the same performance cost as using mipmaps" [V].

---

## 9. Monitor del Performance singleton

Fonte: `classes/class_performance.rst` [V]. Riferimento: Godot 4.x (nomi costanti attuali; non indicato 4.5-4.7 per nessuna costante).

- Il profiler dedicato `tutorials/performance/the_profiler` non esiste [N].
- Costanti utili (UPPER_SNAKE, nome nel codice `Performance.NOME`):
  - `TIME_FPS`, `TIME_PROCESS` ("in seconds. Lower is better"), `TIME_PHYSICS_PROCESS`, `TIME_NAVIGATION_PROCESS` [V].
  - `MEMORY_STATIC`, `MEMORY_STATIC_MAX`, `MEMORY_MESSAGE_BUFFER_MAX` [V].
  - `OBJECT_COUNT`, `OBJECT_RESOURCE_COUNT`, `OBJECT_NODE_COUNT`, `OBJECT_ORPHAN_NODE_COUNT` [V].
  - `RENDER_TOTAL_OBJECTS_IN_FRAME`, `RENDER_TOTAL_PRIMITIVES_IN_FRAME`, `RENDER_TOTAL_DRAW_CALLS_IN_FRAME`: "This metric doesn't include culled objects (either via hiding nodes, frustum culling or occlusion culling)" [V].
  - `RENDER_VIDEO_MEM_USED` ("texture and vertex memory combined, in bytes", "Lower is better") [V], `RENDER_TEXTURE_MEM_USED`, `RENDER_BUFFER_MEM_USED` [V].
  - `PHYSICS_3D_ACTIVE_OBJECTS`, `PHYSICS_3D_COLLISION_PAIRS`, `PHYSICS_3D_ISLAND_COUNT` [V].
  - `NAVIGATION_3D_*`, `NAVIGATION_2D_*` [V].
  - `PIPELINE_COMPILATIONS_CANVAS`, `_MESH`, `_SURFACE`, `_DRAW`, `_SPECIALIZATION` [V]. Introdotti in 4.4 dal contesto del tutorial pipeline [V].
- `TIME_PROCESS` è espresso in secondi, non in millisecondi [V]. Per `TIME_FPS` non ho letto la descrizione.
- **Lossy**: no. Sono monitor di sola lettura.

---

## 10. Renderer: Compatibility, Mobile, Forward+

Fonte: `tutorials/rendering/renderers.rst` [V]. Riferimento: Godot 4.4+ per la nota su Vulkan (testo esplicito).

- Costo base e costo di scaling: Compatibility "Low base cost, but high scaling cost"; Mobile "Medium base cost, and medium scaling cost"; Forward+ "Highest base cost, and low scaling cost" [V].
- Forward+ è il renderer con più funzioni. Solo in Forward+: **VoxelGI, SSIL, SDFGI, Volumetric Fog, Screen-Space Reflections, TAA, Normal/Roughness buffer, CompositorEffect non per Compatibility** [V tabelle].
- SSAO: Compatibility e Forward+ sì, Mobile no [V].
- LightmapGI: Compatibility supporta il rendering del baked ma il baking "requires hardware with RenderingDevice support" [V].
- ReflectionProbe: Compatibility 2 per mesh; Mobile 8 per mesh; Forward+ illimitate [V].
- Compute shader su Mobile: "comes with a performance penalty on older devices" [V].
- Forward+ / Mobile con Vulkan: nel 4.4 "if Vulkan is not supported" il fallback è descritto in `renderers.rst` [V].
- **Lossy**: la scelta del renderer cambia la resa (es. SSR, GI). Non è un'ottimizzazione neutra.

---

## 11. Global Illumination

### SDFGI

Fonte: `tutorials/3d/global_illumination/using_sdfgi.rst` [V].

- "From a performance standpoint, SDFGI is one of the most demanding global illumination" [V].
- Proprietà Environment (in Environment resource) [V]:
  - `Use Occlusion`: "This has a performance cost, so only enable this property if you actually need it" [V].
  - `Bounce Feedback`: default: bounce singolo. "Setting this value above 0.0 ... at a small performance cost" [V]. Valori sensati 0.3-1.0. Sopra 0.5 "can cause infinite feedback loops" [V].
  - `Cascades`: "significantly more expensive on the CPU and GPU" e il costo "increases when the camera moves fast" [V]. Consigliato 4 o meno con camera veloce [V].
  - `Min Cell Size`: più basso = più accurato, "at the cost of lower performance" [V].
  - `Cascade 0 Distance`, `Max Distance`: "SDFGI will not have any effect past this distance" [V].
  - `Y Scale`: 75% o 50% "can provide better quality and reduce light leaks without impacting performance" [V]. Nota: questa è una affermazione del sorgente, non verificata da me.
  - `Energy`: moltiplicatore [V].
- Impostazioni di progetto (Rendering > Global Illumination) [V]:
  - `Sdfgi > Probe Ray Count`: più alto = qualità, "higher GPU usage" [V].
  - `Sdfgi > Frames To Converge`: più alto = qualità, convergenza più lenta. "consider setting this to 30 to improve quality without impacting performance" se non ci sono luci mobili [V].
  - `Sdfgi > Frames To Update Light`: più basso = luci mobili riflesse più veloci, "higher GPU usage". Suggerito 16 per performance [V].
  - `Gi > Use Half Resolution`: buffer GI a metà risoluzione. "saves a lot of GPU time, but it can introduce visible aliasing around thin details" [V]. **Lossy**.
- Caveat: "performance will suffer if the camera moves too fast" [V].
- **Lossy**: sì per la maggior parte delle impostazioni (qualità GI). Use Occlusion e Bounce hanno costo; il Use Half Resolution è lossy.

### VoxelGI

Fonte: `tutorials/3d/global_illumination/using_voxel_gi.rst` [V].

- "VoxelGI is fairly demanding on the GPU" [V].
- `Subdiv`: più alto = più preciso, "at the cost of lower performance, longer bake times and increased storage requirements" [V].
- `Voxel Gi > Quality` Low: "voxel cone tracing will only use 4 taps instead of 6" con meno AO [V]. **Lossy**: sì, meno occlusione ambientale.
- `Gi > Use Half Resolution`: stesso effetto di SDFGI (lossy).
- Il sorgente dice che Godot "can only blend between 2 VoxelGI" nodi [V].
- Solo Forward+ [V].

### LightmapGI

- Fonti: `tutorials/3d/global_illumination/using_lightmap_gi.rst` [V]. Lightmap baked su GPU in compute (funzione, non versione): "much faster than CPU lightmapping" [V `about/list_of_features.rst`].
- Dal **4.4** si possono convertire CSG in MeshInstance3D e poi fare UV2 per il lightmap [V].
- Il baking va fatto solo nell'editor [V features].
- **Lossy**: sì. Un lightmap non è dinamico: "fast, but can't be updated at runtime" [V features].

---

## 12. Environment, post-processing, fog

Fonti: `tutorials/3d/environment_and_post_processing.rst` [V], `tutorials/3d/volumetric_fog.rst` [V].

- Nota generale: "As of Godot 4, Environment performance/quality settings are defined in the project settings instead of in the Environment resource" [V]. Richiede la modalità Advanced.

### SSR

- "rendered at half resolution for performance reasons. Disabling this setting will make the effect render at full resolution, which improves quality at the cost of increased GPU utilization" [V]. **Lossy**: la scelta half res è lossy.
- `Max Steps`: "The bigger this number, the more costly it is to compute" [V].
- `Depth Tolerance`: vedi sezione 13 (cambio default 4.6) [V upgrade 4.6].

### SSAO

- Renderer: Forward+ e Compatibility, non Mobile [V].
- `Radius`: "Higher values ... at the cost of performance and quality" [V].
- `Half Size`: "significantly faster but may miss small details" [V]. **Lossy**.
- Impostazioni di progetto `Rendering > Environment > SSAO`: `Quality` (più alto = più campioni), `Ultra` usa `Adaptive Target` [V].
- Nuovo 4.6: "a simplified version of SSAO is available in the Compatibility renderer ... should perform significantly better on low-end devices" [V]. Solo Radius e Intensity regolabili su Compatibility [V].

### SSIL

- Solo Forward+ [V renderers.rst]. `Half Size`: "rendered at half size and then upscaled before being added to the scene" [V]. Il sorgente letto non dichiara un guadagno numerico per SSIL. **Lossy**: sì (dettagli sottili).

### Screen-space effects: limite noto

- SSR, SSAO, SSIL e glow "do not operate on geometry that is located outside the camera view or is occluded by other opaque geometry" [V]. Attenzione alle variazioni in gioco.

### Volumetric fog (solo Forward+)

- `Rendering > Environment > Volumetric Fog > Volume Size`: "Set a larger size for more detailed fog, set a smaller size for better performance" [V]. **Lossy**: sì.
- `Volume Depth`: "A lower number will be more efficient, but may result in artifacts appearing during camera movement" [V]. **Lossy**.
- `Use Filter`: "substantially blurs the fog which reduces fine details, but also smooths out harsh edges" [V]. Disattivare per dettaglio. **Lossy**.
- Accorciare `Length` nel Environment: "at no performance cost, but at the cost of lower fog range" [V]. **Lossy**.
- Temporal reprojection: "performance cost is minimal" [V].
- Light proprietà `Volumetric Fog Energy`: "has a small performance cost when set above 0.0" [V].
- Noise 3D: "use low texture sizes (64×64×64 or lower)" per performance [V].
- Nota 4.6: "Volumetric fog blending has been changed to be more physically accurate... cause volumetric fog to appear brighter in most scenes" [V upgrade 4.6]. Compensare abbassando density o Volumetric Fog Energy.

### Glow

- Glow supportato in tutti e tre i renderer [V].
- Upgrade 4.6: blend default "Screen", `glow_intensity` 0.8 → 0.3, `glow_levels/2` 0.0 → 0.8, `glow_levels/3` 1.0 → 0.4, `glow_levels/4` 0.0 → 0.1, `glow_levels/5` 1.0 → 0.0 [V upgrade 4.6]. Su Mobile "the rewritten glow effect will look significantly different ... for performance reasons" [V].

### Tonemapper

- AgX: "The slowest tonemapping option" [V class_renderingserver].

---

## 13. Compressione e import delle texture

Fonte: `tutorials/assets_pipeline/importing_images.rst` [V]. Riferimento: Godot 4.x. Le note "High Quality" dicono che il supporto dipende dal renderer.

### Compress > Mode

Tabella del sorgente [V]: "Quality loss":
- Lossless: **None**. Disco compresso, memoria VRAM non ridotta. "This is also the recommended setting for pixel art."
- Lossy: **Slight**. "Video memory usage isn't decreased by this mode" [V].
- VRAM Compressed: **Moderate**. "usually by a factor between 4 and 6"; "should be avoided for 2D" [V].
- VRAM Uncompressed: **None**. Solo per formati non comprimibili [V].
- Basis Universal: **Moderate**. "lower quality compared to VRAM Compressed and slow compression times" [V].

Memoria stimata RGBA8 con mipmap [V]: 1024×1024: Lossless/Lossy 5.33 MiB; VRAM Compressed 1.33 MiB. 4096×4096: 85.33 MiB vs 21.33 MiB. Il sorgente dice che RGB8 è -25% e senza mipmap -25% [V].

### Compress > High Quality

- Default: disabilitato (S3TC/ETC2, "faster but lower-quality"). Abilitato: BPTC (BC7 SDR, BC6H HDR) su desktop, ASTC su mobile [V].
- "High-quality VRAM texture compression is only supported in the Forward+ and Mobile renderers" [V].
- **Lossy**: sì anche con High Quality (è comunque compressione); ma la qualità è superiore a S3TC. Non dichiarato in percentuale.

### HDR Compression

- Default `Opaque Only`: VRAM compression solo per HDR opachi [V].

### Normal Map

- Default `Detect`: convertito in RGTC quando rilevato come normal map [V]. "Given regular texture compression algorithms produce artifacts ... RGTC is the best fit" [V].
- Nota: "Note that RGTC compression affects the resulting normal map image" e il canale blu non è più affidabile per shader custom [V].
- **Lossy**: RGTC è lossy ma più fedele per le normali di quanto VRAM standard.

### Mipmaps

- Default su import 2D: nessuno. Su 3D con `Detect 3D`: mipmap attivi e VRAM Compressed [V].
- "The downside of mipmaps is that they increase memory usage by roughly 33%" [V].
- `Mipmaps > Limit`: "currently not implemented and has no effect" [V].
- **Lossy**: no (i mipmap non cambiano la resa a distanza; evitano grana). Possono rendere la texture più sfocata, con mip bias configurabile [V].

### Detect 3D

- "When a texture is detected to be used in 3D, several import options are changed ... compression mode is changed to VRAM Compressed unless Detect 3D > Compress To is changed" [V]. Il sorgente consiglia di cambiare Compress To o di passare a Lossless se la qualità non va bene [V].

### Nuovi o rinominati

- 4.7 upgrade guide: `ResourceImporterDynamicFont` `hinting` default da `1` a `3` (font, non texture) [V].
- [G] Non ho trovato altri cambiamenti del default di compressione o mipmap per le texture in 4.5, 4.6 o 4.7 [V upgrade guides: non presenti].

---

## 14. Note di versione dalle upgrade guide 4.5, 4.6, 4.7

Fonti: `tutorials/migrating/upgrading_to_godot_4.5.rst`, `..._4.6.rst`, `..._4.7.rst` [V]. Sono le uniche fonti versionate che ho trovato per i rendering change. Le release notes non sono disponibili nelle fonti RST [G].

### Versione 4.4 (dal testo di altre pagine)

- Pipeline precompilation e ubershader [V pipeline_compilations].
- Occlusion con CSG convertiti [V occlusion_culling].
- Vulkan fallback in Forward+ e Mobile [V renderers].
- Conversione CSG in MeshInstance3D utile per il lightmap (UV2) [V lightmap_gi].

### Versione 4.5

- Shader baker su export [V pipeline_compilations].
- Stencil buffer nei materiali StandardMaterial3D; "stencil buffer-based outlines are available" [V standard_material_3d].
- `RenderingServer.instance_reset_physics_interpolation` e `instance_set_interpolated` **rimossi** [V upgrade 4.5, GH-104269]. Nota: rimosse in GDScript (non compatibili).
- `RenderingDevice.texture_create_from_extension` nuovo parametro `mipmaps` [V upgrade 4.5].
- [G] Nessun cambio di default rendering trovato nella guida 4.5 per le proprietà di questa lista.

### Versione 4.6

- Glow: nuovo blend default **Screen** e valori cambiati. Vedi sezione 12 [V upgrade 4.6, GH-110671].
- Volumetric fog: blending "more physically accurate", più luminoso [V upgrade 4.6, GH-112494].
- SSR: `ssr_depth_tolerance` 0.2 → **0.5** [V upgrade 4.6, GH-111210].
- `rendering/reflections/sky_reflections/roughness_layers`: 8 → **7** [V upgrade 4.6, GH-107902]. **Corretto in 4.7** (vedi sotto).
- `rendering/rendering_device/d3d12/agility_sdk_version`: 613 → 618 [V upgrade 4.6].
- Driver Windows per nuovi progetti: D3D12 [V upgrade 4.6, GH-113213].
- Jolt Physics default per nuovi progetti 3D [V upgrade 4.6, GH-105737].
- SSAO semplificato per Compatibility [V environment_and_post_processing.rst, "Since Godot 4.6"].
- MeshInstance3D `skeleton` default cambia [V upgrade 4.6]: "Enable animation/compatibility/default_parent_skeleton_in_mesh_instance_3d ... if the old behavior is needed".

### Versione 4.7

- `rendering/reflections/sky_reflections/roughness_layers`: 7 → **8** (ritorno al default precedente) [V upgrade 4.7, `Core` section].
- `RenderingServer.viewport_set_size` nuovo parametro `view_count` opzionale [V upgrade 4.7, GH-115799].
- `RenderingServer.particles_request_process_time` rinomina `time` in `process_time` e aggiunge `process_time_residual` [V upgrade 4.7, GH-109142].
- `LinearToSRGB` visual shader non clampato in Mobile/Forward+ [V upgrade 4.7, GH-113956]. Effetto sul risultato.
- `CanvasItem` linee senza feather [V upgrade 4.7, GH-105122].
- `Image.save_exr` nuovi parametri [V upgrade 4.7].
- `RichTextLabel.add_image` default `width_in_percent`/`height_in_percent` = 0 [V upgrade 4.7].
- Jolt: `SoftBody3D` cambia massa di default e linear stiffness [V upgrade 4.7]. Non rendering.
- [G] Nessuna nuova impostazione di performance o rendering trovata in 4.7 nelle guide di upgrade.

### Riassunto delle impostazioni rinominate o cambiate (4.5-4.7)

| Impostazione | Cambio | Versione | Qualità o costo |
|---|---|---|---|
| `Environment.glow_blend_mode` | 2 → 1 (Screen) | 4.6 | visivo, più luminoso |
| `Environment.glow_intensity` | 0.8 → 0.3 | 4.6 | visivo |
| `Environment.ssr_depth_tolerance` | 0.2 → 0.5 | 4.6 | visivo |
| `rendering/reflections/sky_reflections/roughness_layers` | 8 → 7 (4.6), 7 → 8 (4.7) | 4.6, 4.7 | visivo |
| `rendering/rendering_device/d3d12/agility_sdk_version` | 613 → 618 | 4.6 | driver |
| `RenderingServer.instance_reset_physics_interpolation` | rimosso | 4.5 | API |

---

## 15. Riepilogo per la scelta "senza perdere qualità"

Classificazione delle leve citate dal sorgente, per decidere cosa è neutro e cosa cambia la resa.

**Neutre (non cambiano la resa, con condizioni)**
- Occlusion culling corretta (Simplification non eccessiva, nessun occluder mobile).
- MultiMesh e instancing automatico (Forward+).
- Caricamento in background (`load_threaded_request`, `use_sub_threads` può rallentare il main thread).
- Precompilazione pipeline, Shader baker (riduce tempi di avvio, non stutter).
- Evitare chiamate di lettura al RenderingServer/PhysicsServer.
- Bake Mode Static per luci (il beneficio è sul costo, ma luci statiche non proiettano ombre sul baked).
- Compressione VRAM **con High Quality** attivo (ma è compressione: non è identica).
- `Distance Fade` solo sulle luci molto lontane, con `distance_fade_length` alto.
- Volumetric Fog `Length` (a costo di range, non di qualità vicina).
- Mipmap su texture 3D (+33% memoria).

**Lossy (cambiano la resa, da misurare caso per caso)**
- Shadow map size (4096 → 2048), filtro ombre Soft Low, 16 bit, blur, `directional_shadow_max_distance`, `blend_splits` off.
- Atlas delle ombre posizionali (quadranti, numero di slot).
- PCSS (disattivare = meno qualità delle penombre).
- Distance Fade su luci.
- Visibility range: tutti i LOD manuali. Fade mode DISABLED = pop-in; SELF/DEPENDENCIES = alpha (costo).
- Materiali semplificati a distanza (normal map, rim, clearcoat, ecc.).
- SSR half resolution, SSAO Half Size, SSIL Half Size.
- SDFGI/VoxelGI: Quality Low VoxelGI (4 taps), Use Half Resolution, Cascades, Probe Ray Count, Frames To Update Light.
- Volumetric fog: Volume Size, Volume Depth, Use Filter.
- Compressione texture: Lossy, VRAM Compressed (Moderate), Basis Universal, Byte data format del vertex animation.
- Glow Mobile: rewritten, aspetto diverso.
- Area light: costo su tutti gli oggetti in Forward+.

**Non lossy, ma costo (da misurare)**
- Spot con ombre invece di omni (costo ridotto, nessun cambio).
- Use Occlusion su SDFGI, Bounce Feedback.
- 32 bit shadow: costo, nessun miglioramento visibile in genere (sorgente: "barely visible").

---

## Gap e limiti

- [G] Release notes 4.7: non trovate nel branch 4.7 (nessun `about/release_notes.rst`) né in un sorgente raggiungibile. Ho usato le upgrade guide come surrogato. Le note di performance e rendering potrebbero essere nella pagina di release, non verificata.
- [G] `tutorials/performance/the_profiler` non esiste nel branch 4.7 [N]. Il profiler e le sue voci potrebbero essere in una pagina diversa non individuata.
- [G] Il file della classe `MultiMeshInstance3D` non contiene una nota di costo: la nota "MultiMesh è costoso" del task non è stata trovata come testo [N].
- [G] Valori default di `Frames To Converge`, `Cascades` SDFGI, `Half Size` SSAO/SSIL non sono indicati nel passo letto: non li ho inventati.
- [G] Le pagine `using_multimesh` e `using_multi_mesh_instance` sono marcate outdated: il loro codice GDScript potrebbe non essere aggiornato alla 4.7.
- [G] Non ho confrontato il branch `master`. Potrebbero esistere modifiche già accettate lì e non ancora in 4.7.
- Il sito renderizzato non è stato usato, come da richiesta.
- Limite: le classi `class_renderingserver.rst` (1.3 MB) e `class_viewport.rst` sono stati letti solo per le ricerche mirate, non per intero.
