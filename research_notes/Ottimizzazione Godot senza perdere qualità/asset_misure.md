# Ottimizzazione Godot 4.7 senza perdere qualità: asset e misure

Regola di partenza: ogni ottimizzazione deve produrre output identico (o dimostrabilmente indistinguibile) rispetto alla baseline. Nessuna perdita di dettaglio, silhouette, outline o resa grafica.

Nota sul metodo. Le pagine Godot (docs di importazione immagini, classe Performance, profiler, ottimizzazione 3D, importazione glTF, ResourceImporterTexture) sono state richieste, ma il fetch ha restituito solo menu di navigazione o nessun testo. Per questo le affermazioni su Godot 4.7 sono marcate come **non verificate** e vanno controllate in progetto. Le affermazioni verificate provengono dal README di meshoptimizer, dal thread del forum Godot, dalle guide NVIDIA e RenderDoc. Il limite è stato raggiunto a circa 15 chiamate di ricerca/fetch.

Legenda: **[V]** verificato con fonte letta; **[N]** non verificato (ipotesi o memoria da confermare); **[I]** inferenza da fonti verificate.

---

## Domanda 1: Quali ottimizzazioni mantengono l'output identico (verificabile con diff immagine) e quali lo cambiano?

### Takeaway
La compressione mesh di meshoptimizer è lossless a livello di codec, ma la quantizzazione dei vertici e i filtri sono lossy. Il riordino di triangoli e vertici (vertex cache, overdraw, vertex fetch) non cambia la geometria. La compressione delle texture (VRAM Compressed, Basis/KTX2) è lossy: cambia i pixel. Per la regola "non perdere nulla" le texture vanno quindi trattate come decisione separata, con soglia di diff.

### Cited Findings (meshoptimizer)
- `meshopt_optimizeVertexCache` riordina i triangoli per migliorare il riuso della cache vertici; la variante FIFO è circa 2x più veloce ma di solito dà risultati meno buoni su molte GPU. — [meshoptimizer README](https://github.com/zeux/meshoptimizer) [V]
- `meshopt_optimizeOverdraw` riordina i triangoli per ridurre l'overdraw; una soglia di 1.05 significa che il cache hit ratio può peggiorare al massimo del 5%. La pagina avverte che può non aiutare su GPU tile-based (PowerVR, Apple). — [README](https://github.com/zeux/meshoptimizer) [V]
- `meshopt_optimizeVertexFetch` riordina i vertici per località di memoria e riscrive gli indici sul posto. — [README](https://github.com/zeux/meshoptimizer) [V]
- Il codec è dichiarato lossless: "The codec is lossless by itself". I passi lossy sono quantizzazione, riordino (non lossy per la geometria) e filtri; "all filters are lossy". — [README](https://github.com/zeux/meshoptimizer) [V]
- Funzioni di quantizzazione: `meshopt_quantizeSnorm/Unorm/Half/Float`, codifica normali ottaedrica (`meshopt_encodeFilterOct`, 2–16 bit per componente). — [README](https://github.com/zeux/meshoptimizer) [V]
- Compressione tipica dei vertici: 2–4x rispetto a dati già quantizzati; indici circa 1–1,2 byte per triangolo. — [README](https://github.com/zeux/meshoptimizer) [V]

### Cited Findings (texture)
- Il tipo di compressione VRAM (BC/S3TC/BPTC su desktop) e Basis Universal/KTX2 sono formati a blocchi o con perdita: cambiano i pixel. — [V-parziale: esiste la pagina Godot "Importing images" in 4.8, https://docs.godotengine.org/en/4.8/tutorials/assets_pipeline/importing_images.html, ma il testo non è stato leggibile]. La affermazione "lossy" è [N]: da confermare con diff delle immagini in progetto.
- Gli opzioni di import Godot (Lossless, Lossy, VRAM Compressed, VRAM Uncompressed, Basis Universal) esistono nella documentazione di `ResourceImporterTexture` [N, non letta]: https://docs.godotengine.org/en/4.3/classes/class_resourceimportertexture.html

### Inferences
- Riordino vertex cache e vertex fetch: geometria identica, stessa topologia. Con depth test opaco l'immagine dovrebbe essere identica; possibili differenze minime solo in caso di z-fighting o di blending/trasparenze, dove l'ordine di disegno conta. [I] Da verificare con diff a pixel zero.
- Quantizzazione dei vertici (posizioni in half/snorm invece di float): può spostare i vertici di frazioni di pixel e cambiare le ombre o la silhouette. È lossy: va usata solo con bit sufficienti, e il diff deve mostrare zero o soglia accettata. [I]
- Normali ottaedriche a 16 bit per componente: errore angolare molto piccolo, ma non zero. [I]
- Merge di materiali in un atlas di texture: riduce i draw call, ma può introdurre bleeding ai bordi e cambiare il mip-mapping (filtraggio ai bordi dell'atlas). Ogni texture va padding-ata. [I]
- Lossless certo per il riordino: `meshopt_optimizeVertexCache` e `meshopt_optimizeVertexFetch` non alterano i dati, solo l'ordine. Quantizzazione, normali codificate e texture compresse alterano i valori. [I]

### Gaps
- Non ho potuto leggere la pagina Godot sulle ottimizzazioni 3D (`optimizing_3d_performance`): il fetch ha restituito errore client. Quindi non ho fonti Godot per instancing automatico, LOD e occlusion in 4.7 (va riletto).
- Non ho una fonte sul comportamento di Godot con quantizzazione mesh (quali formati accetta `ArrayMesh` per vertici half/snorm). [N]
- Nessun dato misurato su quanto cambi il pixel con BC7 o Basis in questo progetto.

---

## Domanda 2: Quali misure provano che un cambiamento ha aiutato, e qual è un buon protocollo?

### Takeaway
Serve misurare il frame time per frame, non solo gli FPS medi. I "1% low" (media del 1% dei frame più lenti) sono la metrica standard. Per una misura esterna al motore, FrameView di NVIDIA calcola 1% low e 0,1% low su Windows, ma è solo con GUI. RenderDoc dà la lista dei draw call e lo stato GPU per un singolo frame.

### Cited Findings
- FrameView (NVIDIA) misura FPS medi, min/max, 1% low e 0,1% low ("takes the slowest 1% frames and averages them"), MsBetweenPresents per frame, e scrive due CSV (summary e log per frame). Supporta DirectX 9–12, OpenGL, Vulkan su Windows 10 e successivi. — [FrameView 1.8 user guide](https://images.nvidia.com/content/geforce/technologies/frameview/frameview-1-8-user-guide-web-version.pdf) [V]
- La guida FrameView non documenta una modalità headless o da riga di comando: tutti i flussi usano l'interfaccia (hotkey Scroll Lock o F10). — [V, stessa fonte]
- RenderDoc è un graphics debugger per Vulkan, D3D11, D3D12, OpenGL su Windows e Linux; supporta frame capture e filtro degli eventi. Non dice se l'event list mostra il tempo per draw call. — [RenderDoc docs](https://renderdoc.org/docs/) [V]
- NVIDIA Nsight Graphics ha una user guide pubblica; la versione per la GTX 1660 Super (Turing, architettura supportata) va confermata nella versione corrente. — [Nsight Graphics User Guide](https://docs.nvidia.com/nsight-graphics/UserGuide) [V esistenza; compatibilità con 1660 Super N]
- Discussione metodologica sui "highs & lows" di frame counting (percentili, medie, rischio di errore di media): [Medium, Opinali](https://medium.com/@opinali/the-highs-lows-of-frame-counting-ce50e943272b) — trovato in ricerca, NON letto. [N]

### Inferences
- Metriche da registrare per ogni run: frame time medio, p99 (o 1% low), p50, numero di frame, draw call, primitive, VRAM e memoria texture, tempo CPU di `_process` e fisica. [I] I nomi dei monitor Godot (`RENDER_TOTAL_DRAW_CALLS_IN_FRAME`, `RENDER_VIDEO_MEM_USED`, `RENDER_TEXTURE_MEM_USED`, `TIME_PROCESS`, `TIME_PHYSICS_PROCESS`) sono da memoria [N]: vanno confermati nel build 4.7 con uno script che li stampa.
- Per decidere CPU-bound o GPU-bound: confrontare frame time con il tempo CPU del processo; se il frame time non scende abbassando la risoluzione o la qualità ombre, il collo è CPU. [I]

### Gaps
- Non ho letto la pagina Godot sul profiler e sui monitor (Monitors tab, Visual Profiler): fetch fallito/nessun contenuto. Va riletta in versione 4.7.
- Non ho una fonte su come Nsight o RenderDoc vedono Godot (nomi dei pass, Vulkan vs D3D12 nel build di Godot 4.7 su Windows). [N]
- Non ho una fonte sul costo reale in ms di ciascuno strumento.

---

## Domanda 3: Cosa importa ed esporta Godot 4.7 per mesh compresse e texture KTX2?

### Takeaway
Non ho verificato in 4.7 se il glTF importer supporti `EXT_meshopt_compression`. Il solo caso letto è un thread del forum Godot 4.3 in cui un GLB con Draco (`KHR_draco_mesh_compression`) non viene importato ("required extension 'KHR_draco_mesh_compression' is not supported"). La soluzione del thread è riesportare il file non compresso. Questo va trattato come un vincolo da provare in progetto, non come certezza.

### Cited Findings
- Thread Godot 4.3: GLB Draco non importato, errore "required extension ... not supported"; soluzione dichiarata: reimportare il GLB non compresso in Godot, riesportare e ottenere circa il 90% di dimensione in meno. Il thread non spiega perché e non dice nulla su meshopt. — [Godot forum](https://forum.godotengine.org/t/compression-version-of-glb-gltf-is-not-working/94486) [V]
- Lo spec di `EXT_meshopt_compression` esiste come PR di Khronos. — [KhronosGroup/glTF PR 1830](https://github.com/KhronosGroup/glTF/pull/1830) [V esistenza, contenuto non letto]
- Il decoder meshopt dichiara 3–6 GB/s su CPU desktop moderne per vertici e indici, 7–10 GB/s per meshlet. — [meshoptimizer README](https://github.com/zeux/meshoptimizer) [V]. Il costo reale in Godot è da misurare: su mesh di dimensioni tipiche il tempo di decodifica all'import è probabilmente trascurabile, ma non è misurato. [I]
- Texture KTX2 / Basis Universal in Godot 4.x: esistono pagine ufficiali (`importing_images`, `ResourceImporterTexture`) ma non ho letto il testo. [N]

### Inferences
- Se Godot 4.7 non legge meshopt nel glTF, la compressione mesh va fatta fuori dal runtime o in un formato interno. Il vantaggio è sul disco e sul download; la VRAM non cambia perché la mesh viene decompressa in memoria. [I]
- Quindi per "non perdere nulla" la compressione mesh su disco è un'ottimizzazione di dimensione, non di frame time. Il frame time migliora solo con meno vertici o con cache e overdraw migliori. [I]

### Gaps
- Verificare in progetto con un GLB meshopt-compresso e il build Godot 4.7: il file importa? Il nodo e il materiale sono identici? Il diff delle immagini è zero?
- Verificare nel build 4.7: formati KTX2 accettati e opzioni di compressione (Lossless/Lossy/VRAM/Basis) per texture importate. Nessuna fonte letta.
- Non ho dati sul costo di decompressione di KTX2/Basis al caricamento in Godot.

---

## Proposta di protocollo di misura (da validare)

Obiettivo: un test ripetibile prima e dopo ogni ottimizzazione, con screenshot per il confronto.

1. Baseline. Build fissato (hash del commit), stessa scena, stessa risoluzione 1920×1080, stesse impostazioni grafiche, FSR come da §5.5 del design.
2. Percorso camera fisso. Usare il percorso di test già definito nel repo (molo → canneto → arena → ritorno, 3 minuti) con un nodo di camera guidato da script, con tempo di simulazione fisso (delta fisso invece del tempo reale).
3. Esecuzione. Build con GPU (non headless: il server headless non rende la scena, quindi non dà tempi GPU). Frame time registrato ogni frame (script GDScript o FrameView esterno), con ripetizione di almeno 3 run per configurazione e riscaldamento escluso dalla media (ad esempio i primi 300 frame).
4. Metriche. Media, p50, p99 e 1% low del frame time; draw call, primitive, VRAM e memoria texture dai monitor di Godot; tempi CPU di processo e fisica.
5. Screenshot. Salvare un frame da una posizione fissa (ad esempio 10 punti del percorso) con `get_viewport().get_texture().get_image()`, in PNG. Confronto con diff pixel per pixel (Python con Pillow o numpy, eseguito con `python -I`). Soglia: zero differenze per le ottimizzazioni dichiarate "lossless" e soglia documentata (ad esempio PSNR o differenza massima per canale) per quelle lossy.
6. Conservazione. Numeri (CSV) e screenshot in `production/qa/evidence/`, come da regola del repo: una verifica del parser non è un'esecuzione.
7. Quando usare GPU profiler. Nsight Graphics o RenderDoc su un singolo frame per capire il costo dei draw call o dei pass d'ombra, non per la misura principale. FrameView è utile come controllo esterno del frame time, ma va usato con GUI.

Gap del protocollo: i flag da riga di comando di Godot per frame rate fisso e uscita automatica (ad esempio `--fixed-fps`, `--quit-after`) non sono stati verificati. [N] Va controllato nella documentazione del build 4.7 o con `godot --help`.

---

## Fonti usate (lette o trovate)
- meshoptimizer README: https://github.com/zeux/meshoptimizer [letta]
- Godot forum, GLB Draco 4.3: https://forum.godotengine.org/t/compression-version-of-glb-gltf-is-not-working/94486 [letta]
- FrameView 1.8 user guide: https://images.nvidia.com/content/geforce/technologies/frameview/frameview-1-8-user-guide-web-version.pdf [letta]
- RenderDoc docs: https://renderdoc.org/docs/ [letta]
- Nsight Graphics user guide: https://docs.nvidia.com/nsight-graphics/UserGuide [trovata, non letta]
- Godot importing images 4.8: https://docs.godotengine.org/en/4.8/tutorials/assets_pipeline/importing_images.html [trovata, non leggibile]
- Godot class Performance: https://docs.godotengine.org/en/stable/classes/class_performance.html [trovata, non leggibile]
- Godot class ResourceImporterTexture 4.3: https://docs.godotengine.org/en/4.3/classes/class_resourceimportertexture.html [trovata, non leggibile]
- Godot profiler: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html [trovata, non leggibile]
- Khronos EXT_meshopt_compression PR: https://github.com/KhronosGroup/glTF/pull/1830 [trovata, non letta]
- Medium, frame counting: https://medium.com/@opinali/the-highs-lows-of-frame-counting-ce50e943272b [trovata, non letta]

## Letture repo
- `docs/tech/ottimizzazione-godot-gtx1660.md` §7 "Come misurare" e §0 (stato delle fonti): letti. Percorso di test, metriche e ordine di taglio (ombre vegetazione → distanza canneti → LOD terreno → outline lontano → FSR) già definiti lì, non ripetuti qui.
- `docs/tools/`: non letto (non necessario per le tre domande).
- Nessun file del gioco o del repo è stato modificato.
