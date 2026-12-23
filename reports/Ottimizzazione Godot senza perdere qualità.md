# Alleggerire Godot 4.7 senza togliere alcun pixel

Per portare il progetto a 1080p e 60 fps su una GTX 1660 Super senza perdere dettaglio, le leve sicure sono quasi tutte di organizzazione: meno nodi con variabili per istanza, shader compilati al caricamento invece che in gioco, GDScript tipizzato nei cicli per frame, vegetazione in MultiMesh per cella e misure ripetibili prima di ogni modifica. La VRAM si esaurisce per il numero di texture uniche caricate in una zona più che per la risoluzione di ciascuna, e a Stillmere parte del problema è già ricondotta alle variabili per istanza dello shader (E-41, E-50). Le leve che cambiano l'immagine, come la compressione BC7 delle texture, la distanza delle ombre, i LOD, gli impostor e l'FSR, esistono ma vanno proposte a Valerio con un diff e una soglia, non attivate. Le pagine Godot 4.7 su luci, occlusione, visibility ranges, pipeline e import sono ora lette dal sorgente, ma non danno costi in millisecondi: nessun risparmio è ancora misurato. La prima azione è quindi fissare la baseline.

Legenda: **[V]** verificato con fonte letta; **[N]** non verificato; **[I]** inferenza.

## Le azioni da fare, in ordine

1. Fissare la baseline: un commit, il percorso molo, canneto, arena, ritorno, tre run con GPU reale, screenshot in `production/qa/evidence/`. [I]
2. Stabilire se la gola di Eight Vales (16,9 ms) è limitata da CPU o GPU con Profiler e monitor di Godot, prima di toccare qualsiasi impostazione. [I]
3. Trovare i nodi con variabili per istanza (tinta, distanza di svanimento) a Stillmere e a Eight Vales, e spostare quei valori in vertex color o in texture di dati a parità di valore, con diff a zero. [I]
4. Inventariare le texture uniche per zona con formato, risoluzione e mipmap reali, senza cambiare nulla: è il dato che decide il budget VRAM. [I]
5. Compilare in caricamento terreno, vegetazione, outline e particelle, e attivare SDFGI, MSAA e ombre solo all'avvio. [V]
6. Tipizzare variabili e funzioni nei cicli per frame di creature e paesani, poi misurare il tempo di `_process`. [V]
7. Controllare che ogni tipo di vegetazione sia un MultiMesh per cella con una sola mesh e un solo materiale. In Forward+ i MeshInstance3D con stessa mesh e materiale opaco o alpha-tested si raggruppano da soli, l'alpha blend no ([optimizing_3d_performance.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/optimizing_3d_performance.rst)) [V]. L'alpha scissor cambia i bordi del fogliame, quindi è una voce lossy da provare con diff e approvazione. [V da repo, I per l'effetto]
8. Presentare a Valerio, con diff e soglia per ciascuna, le leve lossy della sezione dedicata: compressione texture, distanza ombre, FSR, LOD. [I]

## Il budget VRAM dipende da quante texture uniche carichi insieme

Godot documenta che una texture RGBA8 da 4096 pixel per lato, con mipmap, occupa 85,33 MiB in Lossless e 21,33 MiB in VRAM Compressed, cioè un fattore da 4 a 6, mentre i mipmap aggiungono circa il 33% ([importing_images.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/assets_pipeline/importing_images.rst)) [V]. Un formato a blocchi come BC7 usa 8 bit per pixel, quindi una texture 4K in BC7 con mip pesa circa 21,3 MiB, una 2K circa 5,3 MiB e una 1K circa 1,3 MiB [I, calcolo sui bitrate standard non letti in fonte]. Duecento texture 4K occupano così circa 4,2 GB, oltre il 90% del budget di 4,5 GB fissato dal repo, mentre cinquecento texture 2K ne occupano circa 2,6 GB [I]. Il terreno di Terrain3D, con 12 layer da 1K tra albedo e normal, pesa circa 32 MiB e non è il collo di bottiglia [I]. La GTX 1660 Super ha 6 GB di GDDR6 [N, specifica NVIDIA non letta], e parte della memoria va a sistema e driver, quindi il budget utile è inferiore [N].

Una nota di coerenza con la regola di Valerio: la compressione a blocchi cambia i pixel, quindi è una scelta lossy anche se il progetto la usa già per il terreno ([docs/tech/ottimizzazione-godot-gtx1660.md](../docs/tech/ottimizzazione-godot-gtx1660.md)). La tabella Compress > Mode del sorgente 4.7 la classifica come "Quality loss: Moderate" per VRAM Compressed, e il formato BC7 con High Quality è supportato solo in Forward+ e Mobile [V, stessa fonte]. Va confrontata con la baseline con un diff e dichiarata come decisione, non presentata come ottimizzazione gratuita [I].

## Gli hitch di shader si spostano al caricamento, e il buffer delle variabili ha un costo fisso

Prima della 4.4 le pipeline venivano costruite quando un oggetto entrava in vista per la prima volta, e da lì nascevano gli scatti alla prima partita ([pipeline_compilations.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/pipeline_compilations.rst)) [V]. Dalla 4.4 Godot usa ubershader con specialization constants e precompila al caricamento delle mesh e all'aggiunta dei nodi, ma solo con Vulkan, D3D12 o Metal: il renderer Compatibility non ha questa protezione [V]. Istanziare almeno una volta la scena dell'effetto, anche nascosta, precompila la pipeline [V, stessa fonte]. Funzioni di render come MSAA, SDFGI, VoxelGI, ombre a 16 o 32 bit e ombre omni vanno attivate presto, altrimenti la pipeline si compila in gioco. La lista 4.7 include anche Reflection Probes, Motion Vectors, Lightmaps e Multiview [V]. SDFGI, VoxelGI, SSR, SSAO e SSIL attivano anche il buffer normal/roughness [V, stessa fonte].

Dalla 4.5 lo shader baker in export (`Shader Baker > Enabled`, disattivo di default) precompila SPIR-V per Vulkan, DXIL per D3D12 e MIL per Metal. Non compila la pipeline finale del driver, non corregge gli hitch già presenti, aumenta il tempo di export e il PCK di qualche MB, e non funziona con Compatibility, web o export headless. Su Windows copre Vulkan e D3D12, su macOS Vulkan e Metal, su Linux e Android solo Vulkan [V, stessa fonte]. Il rilascio 4.7 cita solo "Pass unique environment uniform buffer", senza numeri ([Godot 4.7](https://godotengine.org/releases/4.7/)) [V per il testo, N per l'effetto].

Il buffer delle variabili globali (`rendering/limits/global_shader_variables/buffer_size`) è una memoria condivisa per tutti i nodi con parametri per istanza. Il limite conta unità uniform e non byte, e il default di 65536 è quello discusso nell'issue [godot #85374](https://github.com/godotengine/godot/issues/85374) [V]. Il registro del repo documenta due aumenti: a 262144 (4 MB) in E-41 per i cespugli neri di Stillmere, poi a 1.048.576 (16 MB, circa 65.536 nodi) in E-50 per i tronchi di Cedar Deep, dove ogni nodo con valori propri occupa 16 posti ([docs/ERRORI.md](../docs/ERRORI.md)) [V, registro interno]. Il costo è una memoria fissa pagata sempre, anche quando i nodi non ci sono [I]. La via senza costo è avere meno nodi con parametri per istanza, spostando i valori in vertex color o in texture di dati, e va provata con diff [I].

## Lossless, lossy e trade-off: cosa si può fare senza chiedere

La regola del progetto è che l'output resti identico. Solo le voci della prima classe possono entrare nel default, le altre richiedono l'approvazione di Valerio.

| Tecnica | Classe | Nota e verifica |
|---|---|---|
| Tipizzare variabili e funzioni nei cicli per frame | Lossless | Il risultato non cambia. Nell'articolo ufficiale del 2020, in build di debug, le operazioni sono più veloci del 25-50% e le chiamate a classi native del 70-150% ([typed instructions](https://godotengine.org/article/gdscript-progress-report-typed-instructions)) [V]. Un test informale del 2024 riporta circa -55% su un solo run ([beep.blog](https://beep.blog/2024-02-14-gdscript-typing)) [V, dato debole]. |
| Precompilazione degli shader e attivazione di feature al caricamento | Lossless | Non cambia il pixel, sposta il costo. Verifica con il log dei hitch in gioco prima e dopo, leggendo `Performance.PIPELINE_COMPILATIONS_SURFACE` e `_DRAW` [V, class_performance.rst]. |
| MultiMesh per cella, una mesh per tipo | Lossless | Riduce i draw call. Limiti: una mesh, un materiale, nessuna collisione, nessun culling per istanza, quindi la visibilità è tutto o niente per l'intero MultiMesh ([repo, §3](../docs/tech/ottimizzazione-godot-gtx1660.md); [using_multimesh.rst, 4.7, outdated](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/using_multimesh.rst)) [V]. |
| Riordino di triangoli e vertici (vertex cache, vertex fetch) | Lossless da verificare | La geometria non cambia. Il README dichiara che gli algoritmi non influenzano l'aspetto, salvo la quantizzazione [V]. Con blend o z-fighting l'ordine può cambiare il pixel: diff a zero [I]. |
| Occluder baked, mai spostati a runtime | Lossless | Culling conservativo: una Simplification alta produce false negative [V, [occlusion_culling.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/3d/occlusion_culling.rst)]. Con poche occasioni può non valere il setup [V]. Forward+ ha già il depth prepass [V]. |
| Meno nodi con variabili per istanza | Lossless | Stessi valori, diff a zero. [I] |
| Compressione texture BC7 o VRAM Compressed | Lossy | Fattore 4-6 di VRAM [V]. La tabella del sorgente la classifica "Quality loss: Moderate" [V]. Richiede approvazione. |
| Distanza e cascate delle ombre, risoluzione dell'atlas | Lossy | `directional_shadow_max_distance` ha default 100.0: un valore più basso dà ombre più nitide e più performance, ma le ombre finiscono prima [V, class_directionallight3d.rst, 4.7]. Atlas posizionale 4096, 2048 per GPU deboli [V]. Richiede approvazione. |
| LOD di vegetazione, impostor, billboard, HLOD | Lossy | Cambia la silhouette a distanza e rischia il pop-in. Richiede approvazione. |
| FSR e scala di rendering | Lossy | Cambia l'immagine. La baseline del progetto già lo usa (design §5.5), va dichiarato. |
| SSAO, SSIL, SDFGI, nebbia volumetrica spenti | Lossy | Cambiano illuminazione e atmosfera. Il sorgente dice che SDFGI è "one of the most demanding global illumination" [V, using_sdfgi.rst]. Costo sul nostro hardware non misurato [N]. |
| Quantizzazione di vertici, normali ottaedriche, atlas di texture | Lossy | Spostamenti sub-pixel e bleeding ai bordi dell'atlas [I]. |
| VAT per la folla lontana | Lossy | Animazione campionata: perde il blend e la reazione al terreno [I]. Il formato colore Byte dà artefatti, Float no [V, animating_thousands_of_fish.rst, 4.7]. |
| Mesh con compressione meshopt nel GLB | Non verificato | Riduce il disco, non la VRAM. Il supporto in Godot 4.7 non è confermato [N]. |

Due trade-off vanno tenuti presenti. Occluder e MultiMesh hanno costi CPU e limiti di gameplay. `AreaLight3D`, nuova in 4.7, costa invece di alleggerire: in Forward+ una area light visibile aggiunge costo a tutti gli oggetti della scena [V, lights_and_shadows.rst, 4.7].

## CPU e draw call: organizzare il mondo costa zero in qualità

Il frustum culling è automatico in Godot [V, optimizing_3d_performance.rst, 4.7]. Il tutorial sui MultiMesh, marcato outdated, dice che per migliaia di oggetti da processare ogni frame l'ottimizzazione consigliata è usare direttamente i server ([using_multimesh.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/using_multimesh.rst)) [V]. Il repo applica un MultiMesh per cella da 32 m, con al massimo quattro LOD per asset, dalla documentazione di Terrain3D 1.2.0, mentre il progetto usa la 1.1.0: va verificato [V da repo, N sulla versione]. Su Terrain3D cambiare il numero di luci direzionali visibili può ricompilare lo shader, e la pagina suggerisce di portare l'energia a zero con un tween invece di spegnere la luce ([Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)) [V]. Lo stesso indirizzo dice che disattivare il backface culling del terreno costa prestazioni, quindi conviene l'alternativa a doppia faccia per le ombre [V per il costo, I per l'equivalenza visiva].

Sullo streaming, il tutorial 4.7 sul caricamento in background chiama `load_threaded_request` in `_ready` e `load_threaded_get` solo quando serve ([background_loading.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/io/background_loading.rst)) [V]. Con `use_sub_threads` il caricamento è più veloce, ma può rallentare il thread principale [V]. Le segnalazioni di stallo sul forum restano [N], perché sono state lette solo dai titoli. Il costo più probabile è l'istanziazione dei nodi sul thread principale, non la lettura dei file [I]. Il registro segnala già un problema di collisione del terreno sui paesani (E-51) [V, registro interno], il cui costo fisico va misurato.

## Misurare prima di toccare: protocollo e problemi noti

Il protocollo è questo. Commit fisso con hash; scena a 1920×1080 con le stesse impostazioni grafiche; percorso di camera guidato da script, con delta fisso, molo, canneto, arena e ritorno, per circa tre minuti; almeno tre run per configurazione, escludendo i primi 300 frame. La misura va fatta con GPU reale, perché il server headless non rende la scena e non dà tempi GPU [I]. Le metriche sono media, p50, p99 e 1% low del frame time, più draw call, primitive, VRAM e memoria texture, e tempo CPU di processo e fisica. I monitor sono verificati nel sorgente 4.7 (`class_performance.rst`): `TIME_PROCESS` è in secondi, `RENDER_TOTAL_DRAW_CALLS_IN_FRAME` esclude gli oggetti culled, `RENDER_VIDEO_MEM_USED` somma texture e vertici [V]. Il tempo GPU non è in quell'elenco [I]. Per i controlli esterni, FrameView di NVIDIA calcola 1% low e 0,1% low ma funziona solo con interfaccia grafica [V]. RenderDoc serve per un singolo frame [V], mentre Nsight Graphics esiste e la compatibilità con la GTX 1660 Super va confermata [N].

Per il confronto a pixel, Pillow o numpy eseguiti con `python -I` bastano: zero differenze per le modifiche lossless e una soglia documentata, come PSNR o differenza massima per canale, per quelle lossy [I]. Numeri e screenshot vanno in `production/qa/evidence/`, come richiede il repo. Il budget di riferimento del repo (§5.5) è di 16,6 ms per frame, con 13 ms di GPU e 8 ms di CPU, 1,5 milioni di triangoli, 1000 draw call e 4,5 GB di VRAM [V, repo]. Il target dell'utente è 16,7 ms: conviene fissare un solo valore.

I problemi noti da colpire sono tre, come riportati nella richiesta. A Stillmere la VRAM è piena per le texture; a Eight Vales e Pianure ci sono draw call e hitch; la gola di Eight Vales arriva a 16,9 ms, cioè 0,3 ms sopra il budget. Queste misure non sono nelle note e non le ho verificate [N]. Per Stillmere, E-41 mostra che parte della pressione viene dai nodi con variabili per istanza. Per Eight Vales e Pianure le cause candidate sono i draw call per cella, la compilazione al primo uso e l'istanziazione sul thread principale [I]. Infine, il target di 60 fps va dichiarato con la scala di rendering usata, perché l'FSR è già nella baseline del progetto e nasconde una parte del costo reale [I].

## Letteratura applicabile in Godot

Le tabelle raccolgono le voci di [letteratura.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/letteratura.md), con la verifica nel sorgente 4.7 dove esiste. Riordino e culling conservativo sono lossless; tutto ciò che cambia distanza, silhouette o luce è lossy.

| Tecnica | Lossless o lossy | Problema per noi | Effort in Godot 4.7 | Fonte |
|---|---|---|---|---|
| Riordino di vertex cache, overdraw e vertex fetch (meshoptimizer) | Lossless: il README dichiara nessun effetto visivo, salvo la quantizzazione | Costo del vertex stage e overdraw su Eight Vales e Pianure | Basso-medio: `gltfpack` nella pipeline glTF. Import meshopt in 4.7 non verificato [N] | [README](https://github.com/zeux/meshoptimizer), letto in cache il 2026-12-08 [V] |
| Culling per angolo solido a time-slice (AC Shadows) | Lossless solo sotto la soglia di visibilità, da provare con diff | CPU e numero di istanze su Eight Vales e Pianure | Giorni, con MultiMesh o pooling [I]. Lo slide è riferito al ray tracing | [SIGGRAPH 2025, slide 34](https://www.advances.realtimerendering.com/s2025/content/Advances%202025%20-%20Raytracing%20the%20world%20of%20Assassin's%20Creed%20Shadows.pdf) [V] |
| Occlusion culling conservativo (`OccluderInstance3D`) | Lossless se conservativo | Draw call e CPU in aree dense | 2-6 ore per occluder manuali [I] | [occlusion_culling.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/3d/occlusion_culling.rst) [V] |
| Precompilazione pipeline e shader baker | Lossless: sposta il costo | Hitch al primo uso su Eight Vales e Pianure | Basso: attivare feature e istanziare le scene in caricamento | [pipeline_compilations.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/pipeline_compilations.rst) [V] |
| Caricamento in background (`load_threaded_request`) | Lossless | Hitch di streaming, da misurare | Basso | [background_loading.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/io/background_loading.rst) [V] |

### Richiede approvazione

Le voci seguenti cambiano l'immagine. Non si applicano senza il via di Valerio, e ciascuna va provata con il controllo visivo indicato.

| Tecnica | Problema per noi | Effort in Godot 4.7 | Controllo visivo richiesto | Fonte |
|---|---|---|---|---|
| Mesh LOD (`meshopt_simplify` o LOD da import) | Triangoli a distanza | Medio | Silhouette e pop-in a più distanze | [README](https://github.com/zeux/meshoptimizer) [V]; `doc_mesh_lod` in [optimizing_3d_performance.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/optimizing_3d_performance.rst) [V] |
| Visibility ranges (fade DISABLED, SELF o DEPENDENCIES) | LOD manuali e HLOD | Basso-medio. Il fade alpha vale solo in Forward+ | Pop e trasparenza durante la transizione | [visibility_ranges.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/3d/visibility_ranges.rst) [V] |
| Impostor e billboard | Alberi e fogliame lontani | Medio-alto, asset da creare | Parallasse, luce e silhouette a distanza | [talk GodotFest 2025](https://media.ccc.de/v/godotfest2025-plants-polygons-and-pixels-large-scale-vegetation-rendering-in-godot) [V]; "single transparent quad" in [optimizing_3d_performance.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/performance/optimizing_3d_performance.rst) [V] |
| Alpha-test semplificato per il fogliame (AC Shadows) | Costo del fogliame in ombra | Medio | Bordi e densità contro la baseline. Lo slide riporta un costo al 60% del riferimento | [slide AC Shadows](https://www.advances.realtimerendering.com/s2025/content/Advances%202025%20-%20Raytracing%20the%20world%20of%20Assassin's%20Creed%20Shadows.pdf) [V] |
| Distanza delle ombre, Distance Fade delle luci, atlas posizionale | Ombre e luci lontane, popping oltre il limite di luci | Basso (proprietà) | Ombre tagliate, luci che spariscono, popping | [lights_and_shadows.rst, 4.7](https://github.com/godotengine/godot-docs/blob/4.7/tutorials/3d/lights_and_shadows.rst) [V] |
| Riduzione della risoluzione delle texture a distanza, streaming | VRAM di Stillmere | Non trattato nelle fonti lette | Grana e sfocatura dei mipmap | [N] |

### Seconda passata: letteratura

Fonti complete, con tag e link: [letteratura_2.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/letteratura_2.md) e [FONTI.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/FONTI.md) (sezione S2). Lette 9 fonti, una solo come abstract (GDC 2019). Nessuna fonte è stata rifiutata dal proxy. Non ho trovato voci JCGT, I3D 2024 o HPG 2025 pertinenti: restano da cercare con titoli precisi.

| Tecnica | Lossless o lossy | Problema | Effort in Godot 4.7 | Fonte |
|---|---|---|---|---|
| Vento per oggetto calcolato nel vertex shader, senza un drawcall per cluster | Lossless | (b) draw call di erba e canne | Ore, shader spaziale. Esempio Godot non verificato [N] | [GPU Gems cap. 7](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-7-rendering-countless-blades-waving-grass) [V] |
| Culling dei fili per frustum e orientamento, poi disegno indiretto (Jahrmann, I3D 2017) | Lossless per frustum e orientamento; lossy per distanza | (b), (d) | Giorni o settimane. Serve compute o RenderingDevice; un MultiMesh con culling per chunk è la versione semplice [I] | [Jahrmann 2017](https://www.cg.tuwien.ac.at/research/publications/2017/JAHRMANN-2017-RRTG/JAHRMANN-2017-RRTG-draft.pdf) [V]: 123 fps a 1024x768 su GTX 780M con 397 881 fili, circa tre quarti scartati |
| Budget di primitive con immagini a layer per la geometria lontana (Aliaga 1999) | Lossy | (b), (d) | Settimane, con preprocessing. Non pratico senza GDExtension [I] | [Aliaga 1999](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Aliaga-SIGGRAPH-1999-Automatic_Image_Placement_to_Provide_A_Guaranteed_Frame_Rate.pdf) [V] |
| Erba come billboard o fili tessellati a LOD (Habel 2007; Jahrmann 2013) | Lossy a distanza | (b) | Giorni (billboard) o settimane (tessellation, non esposta in modo semplice in Godot 4.7) [I] | [Habel 2007](https://www.cg.tuwien.ac.at/research/publications/2007/Habel_2007_IAG/Habel_2007_IAG-Preprint.pdf) [V]; [Jahrmann 2013](https://www.cg.tuwien.ac.at/research/publications/2013/JAHRMANN-2013-IGR/JAHRMANN-2013-IGR-paper.pdf) [V] |
| Ombre tracciate per frustum mescolate con PCSS (HFTS, NVIDIA) | Lossy rispetto a PCSS | (c) | Settimane, shader di luce. Non nel renderer 4.7 [I] | [Story 2016](https://developer.download.nvidia.com/gameworks/events/GDC2016/jstory_hfts.pdf) [V], slide senza numeri in ms |
| Ombre statiche compresse in octree/DAG (Sintorn 2014) | Lossless sui dati, ma solo per luci e geometria statiche | (c), (a) | Molto alto, ricerca. Idea applicabile: lightmap statiche [I] | [Sintorn 2014](https://www.cse.chalmers.se/~d00sint/CompressedShadowsPreprint.pdf) [V] |

Sintesi:
- Le tecniche lossless per erba e vegetazione sono il vento per oggetto nel vertex shader e il culling per frustum e orientamento con disegno indiretto. Entrambe attaccano il problema (b).
- Per le ombre (c) nessuna fonte letta offre un'opzione lossless applicabile in Godot 4.7 senza ricerca o GDExtension. Il primo passo resta misurare il costo per cascata.
- Per la VRAM (a) le fonti lette non trattano lo streaming di texture. Da cercare nella terza passata.
- Il GDC 2019 di Sony (God of War, vento e card-cluster LOD) è a pagamento: letto solo l'abstract [N].

## Impostazioni Godot 4.7 verificate dal sorgente

Nomi e default dal sorgente RST del branch 4.7. Dove il default non è riportato, la cella lo dice. I nomi interni dei project setting vanno confermati nell'editor [I].

| Impostazione | Default verificato | Effetto e nota | Fonte (branch 4.7) |
|---|---|---|---|
| `shadow_blur` (Light3D) | 1.0 | Più alto, ombre più morbide e meno nitide | `classes/class_light3d.rst` |
| `shadow_bias`, `shadow_normal_bias` | 0.1, 2.0 | La normal bias è preferibile: la bias causa peter-panning | `classes/class_light3d.rst` |
| `directional_shadow_mode` | 2 (PSSM, 4 split) | Oggetti grandi disegnati in più split: più draw call | `classes/class_directionallight3d.rst` |
| `directional_shadow_max_distance` | 100.0 | Più basso: ombre più nitide e più veloci, ma finiscono prima | `classes/class_directionallight3d.rst` |
| Positional Shadow atlas (Rendering > Lights And Shadows) | 4096, 2048 per GPU deboli | Risoluzione delle ombre posizionali, costo significativo | `tutorials/3d/lights_and_shadows.rst` |
| `visibility_range_begin`, `_end` e margini | 0.0; fade DISABLED | 0 disattiva il controllo; la distanza si misura dal centro dell'AABB | `classes/class_geometryinstance3d.rst` |
| Use Occlusion Culling (Rendering > Occlusion Culling) | non riportato nel passo letto | Modalità Advanced; a runtime `get_tree().root.use_occlusion_culling` | `tutorials/3d/occlusion_culling.rst` |
| Compress > Mode e High Quality (import texture) | High Quality disattivo | VRAM Compressed è Quality loss Moderate; BC7 solo in Forward+ e Mobile | `tutorials/assets_pipeline/importing_images.rst` |
| Volumetric fog: Volume Size, Volume Depth, Use Filter | non riportati | Più piccolo: più veloce e meno dettaglio | `tutorials/3d/volumetric_fog.rst` |

## Cambi di default 4.6 e 4.7 da controllare con screenshot

La 4.6 e la 4.7 hanno cambiato default che incidono sull'aspetto, e non sono ottimizzazioni. Se il progetto salva i valori nelle risorse Environment il cambio non tocca nulla, se li eredita l'immagine cambia [I]. Screenshot prima e dopo sulla stessa scena, poi Valerio decide se tenere il default o fissare il valore precedente.

- **Glow** (4.6): `glow_blend_mode` diventa Screen, `glow_intensity` passa da 0.8 a 0.3, e `glow_levels/2` a `/5` passano da 0.0, 1.0, 0.0, 1.0 a 0.8, 0.4, 0.1, 0.0 [V, upgrade guide 4.6]. Su Mobile l'aspetto è "significantly different" [V].
- **SSR** (4.6): `ssr_depth_tolerance` da 0.2 a 0.5 [V, GH-111210].
- **Riflessi del cielo**: `rendering/reflections/sky_reflections/roughness_layers` è 8 nella 4.5, 7 nella 4.6 e 8 nella 4.7 [V]. Un progetto aperto in 4.6 può avere valori diversi.
- **Nebbia volumetrica** (4.6): blending più accurato e nebbia più luminosa nella maggior parte delle scene [V]. Compensare con density o Volumetric Fog Energy è un cambio di look da approvare.

## Conclusione

Il risultato più utile per il progetto è uno spostamento di priorità. Il collo di bottiglia è probabilmente meno lo shading puro e più la memoria, gli hitch di compilazione e l'istanziazione sul thread principale. Per questo i primi guadagni vengono dal numero di texture uniche e di nodi con parametri per istanza, non dal taglio delle ombre. La sequenza di tagli già scritta nel repo (ombre della vegetazione, distanza dei canneti, LOD del terreno, outline lontano, FSR) è lossy a ogni passo, quindi contraddice la regola di Valerio: va sostituita da una lista lossless da completare per prima, e solo dopo si presentano le voci lossy per approvazione. La letteratura conferma la stessa linea: le tecniche lossless in Godot 4.7 sono culling conservativo, precompilazione e riordino della mesh.

Nulla di questo è ancora un risparmio misurato. Le cifre di VRAM sono aritmetica su bitrate standard, i costi in millisecondi mancano, e le impostazioni con default non riportati vanno lette nell'editor. Fino alla prima misura con il protocollo sopra, ogni stima resta un'ipotesi.

## Domande aperte e prossimi esperimenti

- Test del GLB con compressione meshopt su Godot 4.7: il file importa, nodo e materiale sono identici, il diff è a zero?
- Test KTX2 e BC7 con diff: su dieci texture di Stillmere, misurare differenza massima per canale, PSNR e VRAM prima e dopo.
- Confermare in Project Settings i nomi interni 4.7 di shader baker, precompilazione, `buffer_size` e impostazioni di ombre e SDFGI.
- Verificare nelle risorse Environment del progetto se glow, SSR, roughness layers e volumetric fog sono salvati o ereditati dai default 4.6 e 4.7.
- Verificare la versione di Terrain3D (1.1.0 nel progetto contro 1.2.0 nella fonte) prima di riusare i suoi limiti di instancer.
- Misurare separatamente il tempo di `instantiate` e di `add_child` durante lo streaming.
- Capire se "Pass unique environment uniform buffer" cambia qualcosa nel progetto, con il profiler.

## Limiti della ricerca

Le pagine Godot lette sono sorgente RST del branch 4.7, non il sito. Non lette: i talk GDC (riferimenti [N]); i paper I3D, HPG e JCGT, quindi la ricerca su culling e LOD si ferma a slide SIGGRAPH e talk GodotFest; Real-Time Rendering per capitoli. Le release notes 4.7 non sono nel branch: al loro posto le upgrade guide 4.5-4.7. Il costo dei MultiMesh non è nel file della classe, quindi resta [I]. Il branch `master` non è stato confrontato. Nessuna misura: i costi in millisecondi restano [I] o [N].

## Fonti

Registro completo in [FONTI.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/FONTI.md), scritto da un passo parallelo. Qui le fonti dei dati nuovi:

- [Godot docs, branch 4.7](https://github.com/godotengine/godot-docs/tree/4.7), con l'elenco dei file letti in [godot_docs_sorgenti.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/godot_docs_sorgenti.md).
- [letteratura.md](../research_notes/Ottimizzazione%20Godot%20senza%20perdere%20qualit%C3%A0/letteratura.md): meshoptimizer, AC Shadows, GodotFest 2025, release 4.7. I link diretti sono nelle tabelle.
- Repo: [docs/tech/ottimizzazione-godot-gtx1660.md](../docs/tech/ottimizzazione-godot-gtx1660.md) e [docs/ERRORI.md](../docs/ERRORI.md).
