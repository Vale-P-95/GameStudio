# Geometria guidata dalla GPU in Godot 4.7.2: cosa si può fare senza toccare il motore

Stato al 25/12/2026. Fonte: sorgente 4.7.2 (`ed1daf0bf`), renderer Forward+, driver Vulkan (il predefinito, `main/main.cpp:2389`).
Segni: **[P]** provato con `engine-check` (in fondo), su Vulkan software; **[S]** letto nel sorgente; **[?]** non verificato qui.
Abbreviazioni, tutte sotto `servers/rendering/`: `mesh` = `renderer_rd/storage_rd/mesh_storage.cpp`, `fwd` = `renderer_rd/forward_clustered/render_forward_clustered.cpp`,
`glsl` = `renderer_rd/shaders/forward_clustered/scene_forward_clustered.glsl`, `cull` = `renderer_scene_cull.cpp`, `rd` = `rendering_device.cpp`, `rs` = `rendering_server.cpp`.
Nessun numero qui è un tempo: i costi in ms vanno misurati sul PC.

## In breve

- L'unica porta per disegnare geometria decisa dalla GPU con materiali, luci e ombre del motore è la **MultiMesh indiretta**. Il compute può scriverne istanze e comandi.
- I vertici e gli indici delle mesh **non** si possono scrivere da compute: si passa da una texture letta nel vertex shader, o da istanze di pezzi già pronti.
- Una GDExtension usa le stesse API esposte a GDScript: è più veloce sulla CPU, ma non apre altre porte ufficiali.
- Mesh shader: assenti.

## 1. Comandi indiretti

| Parola (uint32) | Con indici | Senza indici |
|---|---|---|
| 0 | indexCount | vertexCount |
| 1 | instanceCount | instanceCount |
| 2 | firstIndex | firstVertex |
| 3 | vertexOffset (con segno) | firstInstance |
| 4 | firstInstance | non usata |

- Un comando per superficie, passo sempre di 5 parole (20 byte) anche senza indici: superficie `s` a `s * 20` byte (`fwd:611`, `mesh.h:63`). [S]
- Il motore scrive solo la parola 0; **instanceCount nasce a 0**: finché il compute non scrive non si vede nulla (`mesh:1682-1694`). [P]
- **firstInstance, firstIndex e indexCount scritti da noi sono rispettati** [P]: più superfici possono leggere tratti diversi della stessa lista di istanze. `INSTANCE_ID` è `gl_InstanceIndex` e comprende firstInstance; `VERTEX_ID` è `gl_VertexIndex` e comprende vertexOffset (`scene_forward_clustered_inc.glsl:163`). Su D3D12 [?].
- Ogni superficie è una chiamata con `draw_count = 1` (`fwd:611`): niente multi-draw né conteggio dalla GPU. Per avere N comandi servono N superfici o N nodi, con il loro costo di CPU. Il limite `maxDrawIndirectCount` quindi non conta.
- Il multi-draw esiste solo nei draw list nostri (`draw_list_draw_indirect(..., draw_count, stride)`, `rd:9162`); la variante con conteggio c'è nel driver ma non è esposta a script.
- La passata successiva (`next_pass`) ridisegna la stessa superficie con lo stesso comando (`fwd:4295-4312`). [S]

Trappole di creazione:
- Ordine giusto: `RenderingServer.multimesh_allocate_data(rid, n, 3D, colori, custom, true)`, **poi** la mesh. Riallocare con la mesh già messa azzera il RID dei comandi (`mesh:1584`) [P] e rimettere la stessa mesh non lo ricrea (`mesh:1669`): passare prima da un'altra.
- `allocate_data` esce subito se numero e formati sono uguali, **ignorando** un cambio di `use_indirect` (`mesh:1551`). [P]
- `MultiMesh.instance_count` rialloca **senza** indiretto (`scene/resources/multimesh.cpp:234`). La risorsa non sa della nostra allocazione: il suo `instance_count` resta 0 e `MultiMesh.buffer = ...` non fa nulla, in silenzio (`multimesh.cpp:199`). Usare solo le funzioni di `RenderingServer`.
- Tornare a `visible_instances = -1` scrive **4.294.967.295** istanze nel comando (`mesh:2206-2211`) [P]: può bloccare la scheda. Con 0 il disegno è saltato del tutto (`fwd:351`), utile per spegnere.
- Il buffer dei comandi non viene liberato con la MultiMesh (`mesh:1537-1545`, `1584`): lo libera chi lo ha preso.
- Se si aggiungono superfici alla mesh dopo, i comandi non si aggiornano.

**Livelli di dettaglio automatici: incompatibili.** Il motore sceglie l'index buffer del livello dalla distanza della scatola, ma indexCount resta quello del livello 0 (`fwd:542`, `1106`). Prova: con soglia 1 px metà mesh sparisce, con `indexCount` ancora 12 su un buffer di 6 [P]. La GPU legge oltre la fine: `robustBufferAccess` è spento (`drivers/vulkan/rendering_device_driver_vulkan.cpp:810`), quindi l'esito sulla 1660 è indefinito.
Usare mesh **senza LOD** (`ArrayMesh.add_surface_from_arrays` senza dizionario). Vale anche per la mesh d'ombra creata dall'import: deve avere lo stesso numero di indici.

## 2. Buffer delle istanze

- Tutto float32, nessuna compressione in Forward+: 12 float (3 righe della matrice, traslazione nella quarta colonna), poi 4 di colore se attivo, poi 4 di custom. Passo 48, 64 o 80 byte (`mesh:1575-1580`, `glsl:216-333`). [S]
- `INSTANCE_CUSTOM` arriva a 32 bit pieni: interi esatti fino a 2^24. Per 32 bit di dati usare `floatBitsToUint`, evitando i valori che sarebbero NaN.
- `COLOR` è moltiplicato per il colore del vertice. La normale usa la matrice dell'istanza senza inversa trasposta (`glsl:346`): scala non uniforme per istanza = normali sbagliate, da correggere nello shader.
- La trasformazione serve sempre, anche se lo shader fa da sé: 48 byte per istanza sono il minimo (32 con `TRANSFORM_2D`).

### Vettori di movimento (TAA, FSR2)

- Il buffer **raddoppia** solo alla prima scrittura di una trasformazione o dell'intero buffer **da CPU**, con TAA, FSR2 o un effetto che chiede i vettori attivo (`mesh:1604-1642`, `1888`, `2111`). Il RID **cambia** e il vecchio muore: ogni uniform set nostro va rifatto. Prova: 384 → 768 byte, RID diverso. [P]
- Se scrive solo il compute, il buffer resta singolo e il RID stabile, anche con TAA. [P]
- Allora il motore crede l'istanza ferma: vettore dal solo moto della camera. Spostata dal compute di 5 cm per fotogramma dà **0**, da CPU -0,0125 come atteso [P]. Per geometria ferma, anche con lista rimescolata ogni fotogramma, è giusto; per geometria che si muove o si deforma lascia scie.
- Rimedio provato [P], ma dipende da dettagli interni: una `multimesh_instance_set_transform` su un'istanza di scorta in fondo raddoppia il buffer; poi, ogni fotogramma, `multimesh_instance_set_custom_data` sulla stessa istanza scambia le due metà, e il compute scrive in quella corrente (alterna 0 e `n`). Il motore ricarica solo blocchi di 512 istanze se ce ne sono almeno 4 (`mesh:2273`). Serve lo **stesso indice** per la stessa istanza tra due fotogrammi: niente compattazione.
- Con TAA tutta la passata opaca esegue il **vertex shader due volte** per vertice (`fwd:1863`, `glsl:777-812`). Con FSR2 solo gli oggetti in movimento o con materiale animato, cioè `TIME` + scrittura di `VERTEX` (`fwd:1840`, `1154`).
- Il morphing continuo scritto dal compute in una texture non ha vettori: passare allo shader anche la posizione precedente non basta, perché la seconda esecuzione non si riconosce con un built-in.

## 3. Passate e ombre

| Passata | Usa la MultiMesh indiretta? | Nota |
|---|---|---|
| Prepass di profondità, opaco, trasparente | sì, stessa lista e stesso comando | `fwd:603-611` |
| Ombre direzionali | sì, rifatte ogni fotogramma | ogni cascata ridisegna l'intera lista se la scatola del nodo la tocca |
| Ombre omni e spot | sì, ma **solo quando la luce è "sporca"** | il compute non la sporca: ombra vecchia finché non si tocca il nodo o la luce [P] (`cull:3607`) |
| SDFGI | sì, con la lista di **quel** momento | solo sulle regioni nuove: una lista già scremata lascia buchi finché la regione non si rinnova (`cull:3279`, `fwd:3099`) |
| VoxelGI | bake su CPU dalle istanze della risorsa (vuota, per noi); dinamica solo con `GI_MODE_DYNAMIC` | `scene/3d/voxel_gi.cpp:359`, `cull:4074` |
| Sonde di riflessione | sì, con la lista scremata per la camera | disegnate prima dei viewport (`rendering_server_default.cpp`, `_draw`) |
| Selezione, raggi, `instances_cull_ray` | solo la scatola del nodo | `cull:1195`; collisioni sempre a parte |

- **Lista diversa per le ombre: sì, con due nodi.** Uno per la camera con `SHADOW_CASTING_SETTING_OFF`, uno con `SHADOWS_ONLY` e la sua MultiMesh, scremata per la luce o più grossolana [P]. Un solo nodo non basta: tra ombre e passata opaca non c'è alcun aggancio.
- Lista diversa **per cascata**: no. `IN_SHADOW_PASS` esiste nello shader (`shader_types.cpp:83`), ma dice solo che è un'ombra; far degenerare i triangoli non toglie il costo dei vertici. Per le luci diverse c'è `Light3D.shadow_caster_mask`.
- Per la GI: `gi_mode` disattivato sul nodo indiretto e un sostituto fermo e grossolano. Un nodo `SHADOWS_ONLY` con GI statica entra nella SDFGI senza essere visto dalla camera (`cull:3264-3283` non guarda quel flag). [S]
- Se lo shader scrive `VERTEX`, `POSITION` o scarta pixel, prepass e ombre usano il suo vertex shader e la mesh completa, non quella d'ombra (`scene_shader_forward_clustered.h:298`): il costo dei vertici si paga in prepass, opaco e ogni cascata.
- I contatori del motore non contano le istanze indirette (`fwd:1120`): rileggere i comandi.

### Scatola e scarto

- La scatola segue solo i dati scritti da CPU: se scrive il compute resta vuota e il nodo sparisce. Mettere `custom_aabb`, sul nodo o sulla MultiMesh (`cull:2004`, `mesh:2241`).
- Frustum, occlusione, distanza di visibilità, livello e luci agiscono sul nodo intero, mai sull'istanza. Fuori vista il nodo costa zero sulla GPU: dividere in blocchi serve ancora.
- Con dati già caricati da CPU, cambiare mesh rilegge il buffer dalla GPU e ferma tutto (`mesh:1707-1712`).

## 4. Quando lanciare il compute

Ordine: segnale `frame_pre_draw` → aggiornamento scena → sonde → per ogni viewport: prepass → effetti `PRE_OPAQUE` → ombre → opaco (`rendering_server_default.cpp:443-453`, `fwd:2142`, `2173`, `2182`, `2188`).

- **Il posto giusto è `frame_pre_draw` + `RenderingServer.call_on_render_thread`**: visto da prepass, ombre e opaco dello stesso fotogramma, con thread "Safe" e "Separate" (la coda è FIFO, `rendering_server_default.h:1216`). Accensione e spegnimento nello stesso fotogramma [P], con thread "Safe".
- **`PRE_OPAQUE` è troppo tardi**: il prepass è già disegnato. Un oggetto spento lì lascia un buco nero per un fotogramma [P]. Gli effetti successivi valgono solo per il fotogramma dopo, e non girano per le sonde (`renderer_scene_render_rd.cpp`, `_process_compositor_effects`).
- In `frame_pre_draw` la profondità disponibile è quella del fotogramma prima. Un secondo giro di scarto nello stesso fotogramma, come nei motori a due passate, non è possibile.
- Barriere automatiche: il motore vede le scritture di compute su istanze, comandi e texture e ordina da sé; `barrier()` è deprecata e non fa nulla (`rd:7101`). **Dentro** un compute list invece due dispatch dipendenti chiedono `compute_list_add_barrier`.
- `buffer_update` e `buffer_copy` sono vietati a compute list aperto (`rd:1171`, `1049`). `buffer_get_data` ferma la scheda: solo per strumenti, altrimenti `buffer_get_data_async`.
- Una lista per camera: con più viewport o sonde l'ultimo compute vince per tutti.

## 5. Leggere i vertici da soli

- **Provato**: mesh con soli indici (`ARRAY_FLAG_USES_EMPTY_VERTEX_ARRAY`), posizioni da `Texture2DRD` RGBA32F con `texelFetch(t, ivec2(VERTEX_ID, 0), 0)`; 16.777.215 letto esatto [P]. Senza vertici gli indici sono a 32 bit (`mesh:416`).
- `texelFetch` non filtra e rende il valore del formato: RGBA32F esatto; RGBA16F 11 bit di mantissa (a 8 m passi di circa 8 mm); RGBA16 UNORM 1/65535 della scatola, la scelta migliore per posizioni relative a un blocco.
- Formati accettati da `Texture2DRD` (`texture_storage.cpp:2861-3316`): R/RG/RGBA in 8 UNORM, 16 UNORM, 16F, 32F, **16 UINT** (`usampler2D`), RGB9E5, compressi. **Rifiutati**: R32_UINT, RGBA8_UINT, R11G11B10F, A2B10G10R10. Per 32 bit interi: R32F + `floatBitsToUint`. I formati a 3 canali non sono in genere scrivibili da compute [?].
- `Texture2DRD`: solo 2D, 1 strato, con `TEXTURE_USAGE_SAMPLING_BIT`, texture originale e non vista condivisa (`texture_storage.cpp:2163-2182`). Non possiede la texture: liberarla prima lascia il materiale con un RID morto. Su RGBA8 usare sampler senza `source_color`.
- Gli shader spaziali non hanno buffer di archiviazione né `gl_DrawID`; l'array di uniform ha il limite dell'uniform buffer (`LIMIT_MAX_UNIFORM_BUFFER_SIZE`).

**Costo dei vertici** (ragionamento, non misura): senza indici ogni triangolo costa 3 esecuzioni e nulla è condiviso; con indici una griglia grande tende a 0,5 per triangolo e un meshlet da 64 vertici / 124 triangoli a circa 0,5. Quindi 4-6 volte più lavoro, ripetuto per prepass, opaco (doppio con TAA) e cascate, più i texelFetch.
Conseguenza: preferire **un modello di pezzo con indici ottimizzati, ripetuto come istanza** (stessa topologia, posizioni diverse da texture), non triangoli sciolti. I meshlet con topologia diversa nello stesso comando vogliono triangoli degeneri o indici letti da texture, e in quel caso il riuso si perde.

## 6. Scrivere i buffer delle ArrayMesh

- Il vertex buffer riceve l'uso "storage" solo con ossa o blend shape; attributi e indici mai (`mesh:377-428`). [S]
- Nessuna funzione dà i RID di quei buffer: `*_rd_rid` esiste solo per MultiMesh (`rs:2489-2490`) e per le texture (`rs:2299`).
- `mesh_surface_update_vertex/attribute/skin/index_region` (`rs:2384-2387`) caricano da CPU senza ricreare la mesh: strada valida per lo streaming a blocchi. La scatola non si aggiorna.
- Indovinare il RID con `rid_from_int64` e copiarci sopra con `buffer_copy` è forse possibile, ma non è un'API: da non usare. [?]
- Buffer di vertici nostri scrivibili da compute (`BUFFER_CREATION_AS_STORAGE_BIT`, `rd:9591`) servono solo in draw list nostri dentro un `CompositorEffect`: niente materiali, luci, ombre o GI del motore.

## 7. Limiti e mesh shader

- Mesh e task shader: nessuna traccia in `core`, `drivers`, `servers`, `doc`; gli stadi esposti sono vertex, fragment, tessellazione, compute e raytracing (`rendering_device_commons.h:590-599`). Il dispositivo Vulkan nasce senza quell'estensione, quindi neppure una GDExtension può accenderla sul dispositivo del motore. [S]
- Dimensioni a 32 bit: un buffer sta sotto 4 GiB (`rd:1448`). 1 M di istanze a 64 byte = 64 MB, 128 se raddoppia.
- 1660 Super, valori **attesi, non verificati** (gpuinfo.org non raggiungibile) [?]: storage buffer fino a 4 GiB, uniform buffer 64 KB, texture 2D 32768, push constant 256 byte. Leggerli sul PC con `RenderingDevice.limit_get`; restare comunque su 16384 e 128 byte.

## Prova

`/home/user/tools/data/engine-check/run.sh` (fuori dal repository; prima volta con `--import`). Le tre affermazioni più rischiose, tutte confermate:

1. `frame_pre_draw` vale per lo stesso fotogramma, `PRE_OPAQUE` rompe il prepass.
2. Con i LOD automatici il comando indiretto non corrisponde all'index buffer.
3. Scritture da CPU con TAA cambiano il RID e raddoppiano il buffer; quelle da compute non danno vettori di movimento.

Provati anche firstInstance/firstIndex, il nodo solo ombre, le ombre spot ferme e la mesh senza vertici. Non provati: SDFGI, VoxelGI, sonde, disegno indiretto senza indici, thread "Separate", FSR2, D3D12 e la 1660 reale.
