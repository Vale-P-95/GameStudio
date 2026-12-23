# Godot 4.7 (Forward+): alleggerire GPU e VRAM senza perdere dettaglio

Data della ricerca: 23/12/2026. Obiettivo: 1080p, 60 fps (16,7 ms), GTX 1660 Super 6 GB, mondo aperto stilizzato (Terrain3D, vegetazione, shader di outline).

Nota di perimetro: il file `docs/tech/ottimizzazione-godot-gtx1660.md` copre già Terrain3D, instancer, regole di vegetazione e il percorso di misura. Qui non lo ripeto: uso quel documento come base e aggiungo i punti sotto.

Nota sulle fonti: le pagine ufficiali `docs.godotengine.org/en/stable/...` sono state tagliate dalla navigazione (il corpo non arriva), quindi ho letto le stesse pagine dalla copia `.rst` su GitHub (godot-docs). La pagina ufficiale su shadows, SDFGI e LOD **non** è stata letta con successo (limite di fetch) e i numeri su quei punti restano lacune.

---

## Domanda 1: quali impostazioni di Godot 4.7 cambiano il costo GPU senza cambiare l'immagine a 1080p?

### Takeaway
Non ho trovato nessuna impostazione ufficiale di 4.7 che dichiari "costo ridotto, immagine identica" per il Forward+. Le uniche cose che sono certe sono: il batching automatico delle istanze (stessa mesh e stesso materiale), il depth prepass già attivo in Forward+, e la scelta di non attivare effetti costosi (SDFGI, VoxelGI, SSAO, SSIL, nebbia volumetrica) se non servono. Il resto va misurato nel progetto. La tabella di classificazione è sotto.

### Cited Findings
- 4.7 è uscita come stabile: la pagina ufficiale di rilascio riporta, tra le novità di rendering, "Pass unique environment uniform buffer" (una memoria uniform per ogni passaggio di render, "speeds up rendering", senza numeri), `AreaLight3D` (luci d'area rettangolari con ombre più morbide e riflessi più realistici, senza dato sul costo), miglioramenti di clearcoat in `BaseMaterial3D`, scaling a vicinanza (nearest) per i viewport 3D ("roughly identical to bilinear" in prestazioni), e output HDR su alcune piattaforme — [Godot 4.7 release page](https://godotengine.org/releases/4.7/). La parte visibile della pagina non cita Forward+, SDFGI, SSAO, nebbia volumetrica, LOD o shader compilation.
- Nei 4.4+ la pagina ufficiale di "Reducing stutter from shader (pipeline) compilations" dice che le feature di render (MSAA, SDFGI, VoxelGI, motion vectors, normal/roughness, ombre 16/32 bit, ombre omni) sono da "incontrare" presto, altrimenti la pipeline si compila in gioco — [godot-docs pipeline_compilations.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/pipeline_compilations.rst). Quindi attivare o disattivare SDFGI/MSAA a runtime è anche un costo di stutter, non solo di GPU.
- La stessa pagina dice che "Normal and Roughness" è attivato da SDFGI, VoxelGI, SSR, SSAO, SSIL: attivare uno di questi attiva anche quel buffer — stessa fonte.
- Terrain3D doc (già nel repo): `Cast Shadows` del terreno spento se l'illuminazione lo consente — citato nel documento del repo, da confermare con confronto visivo.
- Opinione di terze parti, non ufficiale (StraySpark, che vende un MCP server per Godot): SSAO e nebbia volumetrica "add up" su hardware modesto, SDFGI "moderate–high" senza numeri, MSAA 4x a 1440p "real bill"; nessun dato di benchmark — [StraySpark guide 2026](https://www.strayspark.studio/blog/godot-3d-optimization-guide-2026). Da usare solo come ipotesi.

### Classificazione delle tecniche (lossless / lossy / trade-off)

| Tecnica | Classe | Note |
|---|---|---|
| Stessa mesh + stesso materiale tra molti nodi (batching Forward+, opaco o alpha-test) | Lossless | Solo cambiare i materiali per mesh li rompe. Alpha-blend non batcha. Dal doc del repo. |
| Depth prepass e occlusion culling (occluder baked) | Lossless | Serve geometria che occlude; nelle aree aperte rende poco. |
| Ombre: ridurre la distanza (`directional_shadow_max_distance`) o il numero di cascate | Trade-off | Visibile solo alle distanze tagliate; con 150 m e 3 cascate il taglio è all'orizzonte. Il numero reale va testato. |
| Ombre: risoluzione atlas più bassa | Lossy | Ombre più sfocate sui bordi. Da misurare. |
| Ombre della vegetazione solo LOD0/LOD1 (`last_shadow_lod`, `shadow_impostor` del repo) | Trade-off | Le ombre lontane spariscono; con cespugli piccoli la differenza di solito non si vede. |
| SDFGI / VoxelGI spenti | Lossy (perde GI indiretta) | Non ho dati ufficiali su costo; spegnerli riduce anche il rischio di stutter della pipeline. |
| SSAO / SSIL a qualità bassa | Lossy | Ambient occlusion più debole. |
| Nebbia volumetrica spenta, nebbia di profondità semplice | Lossy (cambia l'aspetto) | Il repo già la prevede off. |
| FSR / scaling 3D | Lossy (in parte) | Dipende dal preset; l'"upscale" non è identico alla risoluzione nativa. Non è "zero visibile", va confrontato. |
| Texture compresse (VRAM Compressed) | Lossy ma non percepibile su albedo/normal tipiche | Vedi Domanda 2. |
| Output HDR, AreaLight3D | Non è un risparmio | AreaLight3D è una luce nuova: costa, non alleggerisce. |

### Inferences
- Le impostazioni 4.7 che davvero fanno "zero cambiamento visivo" a 1080p sono quelle di gestione (batching, culling, non attivare feature inutili). Non ho trovato un flag ufficiale di 4.7 che riduca il costo di un effetto mantenendo lo stesso pixel.
- Ogni volta che si attiva o si disattiva una feature a runtime (SDFGI, MSAA, VoxelGI, ombre omni) ci si espone a stutter: va decisa all'avvio o in una schermata di caricamento.

### Gaps
- Nessun numero ufficiale su costo di SDFGI, SSAO, SSIL, nebbia volumetrica in 4.7 (pagina `using_sdfgi` non letta; la pagina di rilascio non li cita).
- Nessun numero ufficiale su ombre (PSSM 2/4, `directional_shadow_size`, `directional_shadow_max_distance`, nomi esatti delle impostazioni di progetto): la pagina `lights_and_shadows` non è stata letta (fetch limitato).
- Nessun numero ufficiale su visibility range, mesh LOD automatico (`mesh_lod_threshold`), distance fade: pagine non lette. Il repo già segnala questo come "da misurare".
- Non ho verificato se "Pass unique environment uniform buffer" cambi qualcosa per il progetto: serve un profiler.

---

## Domanda 1b: ombre, LOD e vegetazione (punti richiesti dall'obiettivo)

### Takeaway
Le leve che non cambiano l'immagine sono: distanza delle ombre e cascate (con test), LOD di vegetazione con ultimo LOD come billboard, e niente ombre sulle luci omni/spot. Tutti i numeri di distanza e cascate sono da misurare: non ho letto la fonte ufficiale.

### Cited Findings
- Terrain3D instancer: un MultiMesh per cella da 32 m, max 4 LOD per asset, `last_shadow_lod`, `shadow_impostor`, nessuna collisione per i MultiMesh — riportato nel documento del repo (fonte: doc Terrain3D 1.2.0; il repo usa 1.1.0, da verificare).
- StraySpark (non ufficiale): "PSSM 4 splits for open worlds, 2 splits or orthogonal for tighter scenes"; suggerisce 30–60 m di distanza per il clutter piccolo, senza benchmark — [StraySpark guide](https://www.strayspark.studio/blog/godot-3d-optimization-guide-2026).
- Pipeline precompilation (4.4+): `VoxelGI` istanziato a runtime o MSAA attivato a runtime causa ricompilazione — [pipeline_compilations.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/pipeline_compilations.rst).

### Inferences
- Per un mondo aperto con camera a terra, 2 cascate con distanza molto più corta di 150 m sono la combinazione più probabile a parità di look vicino; ma la scelta va confrontata a screenshot con il percorso di test del repo.
- Il billboard come ultimo LOD di vegetazione è lossy alla distanza ma invisibile oltre la soglia di nebbia; va valutato con screenshot.

### Gaps
- Nessuna fonte ufficiale letta su shadow split, atlas e distanza.
- Nessuna fonte ufficiale letta su visibility range fade e LOD automatico in 4.7.

---

## Domanda 2: VRAM dei formati texture e dei mip per un budget da 6 GB (GTX 1660 Super)

### Takeaway
Godot "VRAM Compressed" riduce la memoria di un fattore 4 (RGBA) o circa 6 (S3TC opaco) rispetto a Lossless, e i mipmap aggiungono circa il 33%. Con un 4K non compresso una singola texture costa 85 MiB con mip. Il problema di memoria in un'area è quindi più probabilmente il numero di texture uniche grandi caricate insieme che la singola risoluzione: va misurato.

### Cited Findings
- Godot offre per "Compress > Mode": Lossless (default, nessuna perdita, molta VRAM), Lossy (WebP, file piccoli ma stessa VRAM di Lossless), VRAM Compressed (default per il 3D; S3TC, BPTC o ETC2; "memory usage usually drops by a factor of 4 to 6"; da evitare per la 2D), VRAM Uncompressed, Basis Universal (VRAM come VRAM Compressed, qualità più bassa) — [importing_images.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/assets_pipeline/importing_images.rst).
- `Compress > High Quality`: spento = S3TC su desktop (DXT1 per opaco, DXT5 per trasparente o normal map); acceso = BPTC su desktop (BC7 per SDR, BC6H per HDR). Non disponibile nel renderer Compatibility — stessa fonte.
- `Mipmaps > Generate`: aggiungono circa il 33% di memoria — stessa fonte.
- Tabella della pagina (RGBA8, con mipmap): 1024² Lossless 5,33 MiB, VRAM Compressed 1,33 MiB; 2048² Lossless 21,33 MiB, VRAM Compressed 5,33 MiB; 4096² Lossless 85,33 MiB, VRAM Compressed 21,33 MiB. RGB8 senza alpha risparmia il 25%; spegnere i mipmap risparmia un altro 25% — stessa fonte.
- Il repo (E-41 e E-50 in `docs/ERRORI.md`) registra un problema diverso dalla VRAM delle texture ma nella stessa famiglia di "memoria esaurita": la memoria condivisa per le variabili di istanza degli shader (`buffer_size`), che ha prodotto errori e colori sbagliati, non un out-of-memory di texture.

### Inferences (calcolo, non dato di fonte)
- Bitrate di riferimento dei formati: BC1/DXT1 = 4 bit/px, BC7 e DXT5 = 8 bit/px, RGBA8 = 32 bit/px. Con i mip (+33%): texture 2K BC7 ≈ 5,3 MiB; 4K BC7 ≈ 21,3 MiB; 1K BC7 ≈ 1,3 MiB; 2K BC1 ≈ 2,7 MiB. Coerente con i valori della tabella Godot (che sono 1 byte/px per VRAM Compressed).
- Budget indicativo: con 4,5 GB di VRAM (budget del repo §5.5), 200 texture 4K BC7 occupano 4,2 GB da sole. 500 texture 2K BC7 occupano 2,6 GB. Il numero di texture uniche per zona è il fattore decisivo, più della risoluzione di ciascuna.
- Per il terreno del repo (12 layer 1024² albedo + normal): con BC7 per layer 1K ≈ 1,3 MiB per mappa, 24 mappe ≈ 32 MiB. Non è il collo di bottiglia, ma va verificato se Terrain3D tiene le texture come array non compresso.
- La VRAM utile di una GTX 1660 Super da 6 GB è inferiore a 6 GB per sistema operativo e driver (valore tipico: qualche centinaio di MB). Non ho fonte per la cifra esatta: va misurata con la query del driver o con il profiler di Godot.
- Un 1660 Super ha 192 bit di bus e 6 GB GDDR6 (dato di specifica NVIDIA, non letto in questa sessione): la banda, non solo la capienza, conta a 1080p con molte texture.

### Gaps
- Non ho letto NVIDIA o Khronos sui bitrate BC1/BC7 (il valore 4/8 bit/px è la specifica standard, ma non l'ho verificato con fonte in questa sessione).
- Non ho misurato come Terrain3D 1.1.0 memorizza le texture di layer (compresse o no).
- Nessuna fonte su quanti MB il driver riserva sul 1660 Super.

---

## Domanda 3: cause dei hitch di compilazione shader in Godot 4.x e cosa fa 4.7 per prevenirli

### Takeaway
Gli hitch sono causati dalla compilazione delle pipeline del driver al primo uso di una combinazione (shader + stato). Godot 4.4 introduce ubershader e precompilazione all'avvio/caricamento mesh; Godot 4.5 introduce lo shader baker in export (non risolve gli hitch già esistenti, riduce il tempo di primo avvio). Per 4.7 non ho trovato una nota ufficiale di compilazione: le note visibili parlano solo di stato "Pass unique environment uniform buffer". Il Compatibility renderer non ha questa protezione.

### Cited Findings
- Causa: la compilazione della pipeline è "an expensive operation required by the engine to be able to draw any kind of content with the GPU". Una shader può richiedere decine di pipeline, perché lo stato è più grande del codice; le cache del driver si svuotano agli aggiornamenti — [pipeline_compilations.rst](https://github.com/godotengine/godot-docs/blob/master/tutorials/performance/pipeline_compilations.rst).
- Prima di 4.4 le pipeline erano costruite quando l'oggetto entrava in vista per la prima volta, causando stutter alla prima partita — stessa fonte.
- Godot 4.4+: ubershader con specialization constants (una pipeline precompilata, varianti in background); precompilazione al caricamento (mesh loading e add node); monitor del debugger: Canvas, Mesh, Surface, Draw, Specialization. Il monitor Draw non dovrebbe succedere in 4.4+ e va segnalato — stessa fonte.
- Godot 4.4+: scene istanziate solo via script possono essere precompilate se istanziate una volta, anche nascoste — stessa fonte.
- Godot 4.5+: shader baker in export (`Shader Baker > Enabled` nel preset di export, off di default). Bake solo SPIR-V (Vulkan), DXIL (D3D12), MIL (Metal), non la pipeline finale del driver. Supporto: Windows Vulkan e D3D12; macOS Vulkan e Metal; Linux e Android solo Vulkan. Non supportato con Compatibility, web, o export headless. Aumenta il tempo di export e il PCK di qualche MB. Non corregge hitch già esistenti — stessa fonte.
- Renderer: ubershader e precompilazione richiedono Vulkan, D3D12 o Metal; Compatibility non li ha, e va mitigato facendo apparire materiali e particelle per almeno un frame durante il caricamento — stessa fonte.
- Global shader uniforms (`rendering/limits/global_shader_variables/buffer_size`): nel thread di issue, il limite conta uniform, non byte. Default 65536 in 4.2.rc2, 16384 in 4.2.1 per il warning su Compatibility; 4.3beta2 con PR 92568 avvisa e ripiega su 4096 su desktop, ma il default resta 65536; il thread non conferma una soluzione finale — [godot issue #85374](https://github.com/godotengine/godot/issues/85374).
- Dal repo (E-41, E-50 in `docs/ERRORI.md`): il limite a 65536 unità dava circa 4.000 nodi con shader per istanza; portato a 262144 (4 MB) in E-41, poi a 1.048.576 (16 MB, 65.536 nodi) in E-50 — stessa interpretazione: ogni nodo con variabili per istanza occupa 16 posti.

### Inferences
- `buffer_size` è una memoria condivisa per tutti i renderer; alzarla costa memoria costante (il calcolo "16 byte per posto" deriva dai numeri del repo e da vec4, non è letto da fonte). Il costo è in VRAM o in RAM, non solo in CPU; il thread non misura il costo di upload per frame.
- Per il progetto, il modo a costo zero è non avere molti nodi con variabili per istanza (tinta, distanza di svanimento), perché ogni nodo occupa posti. Una alternativa è mettere i parametri nel vertex color o nelle texture di dati, senza variabili per istanza: va provata.
- Per evitare hitch in Forward+: attivare MSAA, SDFGI, VoxelGI, ombre 16/32 bit o omni a caricamento, non a metà gioco; scaldare in caricamento gli shader del terreno e della vegetazione; non istanziare scene con materiali nuovi a runtime senza una istanza nascosta precedente.

### Gaps
- Non ho trovato una nota ufficiale su 4.6 o 4.7 che cambi la compilazione o lo shader baker. "Pass unique environment uniform buffer" è l'unico cambiamento di rendering letto in 4.7 con relazione diretta, senza dati.
- Non ho letto la pagina GitHub di `shader_compiler` o dei setting di precompilazione (nomi esatti delle impostazioni di progetto): da verificare nel progetto con Project Settings.
- La soluzione finale a `buffer_size` (warning, nuovo default o rename `max_items`) non è confermata.

---

## Risposte alle domande chiave (sintesi)

1. **Impostazioni 4.7 con zero cambio visivo a 1080p**: nessuna dichiarata ufficialmente. Le leve sicure sono batching (stesso materiale), culling e non attivare feature inutili. Il resto è trade-off da misurare.
2. **VRAM per 6 GB**: BC7 o VRAM Compressed con mip per tutte le texture, risoluzione per classe (terreno 1K, props 1K-2K, personaggi 2K, hero 4K solo se serve), e soprattutto contare le texture uniche per area. Il budget del repo è 4,5 GB.
3. **Hitch di shader**: causati dalla compilazione pipeline al primo uso. Godot 4.4 precompila e usa ubershader; 4.5 aggiunge lo shader baker in export. Per 4.7 non ho dato specifico. Il limite `buffer_size` è un problema separato, con costo in memoria.

## Lacune da chiudere prima di decidere
- Leggere le pagine ufficiali (lights_and_shadows, using_sdfgi, visibility ranges, mesh LOD, viewport settings) con un fetch riuscito o copia locale della documentazione 4.7.
- Verificare i nomi esatti delle impostazioni di progetto 4.7 nel progetto (Project Settings) prima di scriverle in documenti di produzione.
- Misurare con il percorso di test del repo: VRAM reale via monitor di Godot, texture uniche per zona, numero di nodi con variabili per istanza.
