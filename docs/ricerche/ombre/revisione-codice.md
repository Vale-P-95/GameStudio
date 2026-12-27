# Revisione del codice: ombre d'orizzonte

Revisore diverso dall'autore. Codice letto in `ramo di lavoro` (b4bb25f5), nessun file modificato.
Prove eseguite con Godot 4.7.2 in due modi: headless, e Forward+ su lavapipe (Vulkan software). Script e uscite in `una cartella temporanea, non conservata`.
Nessun millisecondo della GTX 1660 Super è stato misurato: i tempi sotto sono CPU del cloud.

## Verdetto

- **Da spento va bene.** Resta un nodo senza `_process`; shader, sole e materiali non vengono toccati. Lo dico dalla lettura del codice, non da un confronto pixel per pixel.
- **La memoria GPU si libera.** Tre cicli acceso/spento: +51,3 MB acceso, 0,0 MB residui ogni volta.
- **Non è pronto da accendere.** Ci sono tre difetti bloccanti: due alberi su tre trattati come muri, conflitto con la memoria del suolo, blocco di 4-6 s.

## Difetti in ordine di gravità

### 1. BLOCCANTE. 511 alberi su 751 sono muri pieni fino a terra
`src/rendering/horizon_shadows.gd:13-15, 92-94`

`is_crown` cerca parole ("tree_poplar", "orchard"...) nel percorso del nodo e nel nome della mesh. Le mesh d'ombra di `TreeLibrary` e `LandDressing` non hanno né nome né percorso, quindi conta solo il nome del nodo:

| Gruppo | Alberi | Altezza max | Riconosciuti come chioma |
|---|---|---|---|
| `Objects/@MeshInstance3D@…/Shadow` (alberi piazzati) | 466 | 18,8 m | no |
| `Dressing/ridge_poplars` | 34 | 10,7 m | no: "poplars" non contiene "tree_poplar" |
| `Dressing/road_poplars` | 11 | 10,7 m | no |
| `Dressing/thicket_oaks` | 240 | 9,7 m | sì ("oak") |

Verifica sul campo, sotto un pioppo: suolo 35,2, solido 43,5, chioma assente. La tavola di confronto quindi mostra ombre d'albero troppo piene. È il primo motivo per cui la luce non passa sotto le chiome.

Correzione: riconoscere la chioma dal materiale. Se una superficie usa uno shader che finisce in `leaves.gdshader` e l'ingombro è alto almeno 3 m, è una chioma. Provato: trova esattamente i quattro gruppi della tabella. La soglia serve, perché ginestre e cespugli (circa 2 m) devono restare solidi.
Il test unitario non copre `is_crown`: aggiungere un caso con una mesh senza nome.

### 2. BLOCCANTE. Conflitto con GroundMemory (PR 720)
`src/rendering/horizon_shadow_code.gd:28-31`, `src/rendering/horizon_shadows.gd:80, 102`

`GroundMemoryCode.fits` resta vero, ma non basta. Riprodotto in Forward+:

| Ordine | Risultato |
|---|---|
| ombre, poi memoria | `GroundMemory: 'hs_lit' : no matching overloaded function found`. `keep()` risponde comunque `true`, ma non dipinge nulla: 0 tessere |
| memoria, ombre, poi di nuovo `keep()` (cambio qualità) | le ombre spariscono dallo shader; `is_enabled()` resta vero e il sole resta a 60 m: **niente ombre oltre 60 m** |
| ombre, memoria, ombre spente | `_original` cancella anche la memoria del suolo |
| poi `forget()` | rimette il codice con `hs_lit`: da lì `set_enabled(true)` fallisce sempre |

- **Causa 1:** `painter()` copia nel compute tutto il corpo di `fragment()` fino a `END_OF_BLEND`, compresa la riga `hs_value = hs_lit(...)`, ma scarta gli `#include`.
- **Causa 2:** i due moduli salvano e ripristinano ognuno l'intero codice, come se fosse solo suo.
- **Quando succede:** in `floe_world.gd:263-281` la memoria si accende con `call_deferred` da `apply_quality`. Se la PR 720 copia lo stesso schema, `keep()` arriva dopo le ombre: è proprio il primo caso.

Correzione minima, tutta nei file delle ombre:
1. Mettere la lettura **dopo** `END_OF_BLEND`, per esempio subito prima di `ROUGHNESS = roughness;`. Il compute così non la vede.
2. Allo spegnimento togliere solo i propri pezzi dal codice corrente (`unpatched(code)`), senza ripristinare `_original`.
3. In `_process`, o su un segnale, controllare che lo shader contenga ancora l'include e altrimenti riapplicare la modifica. `keep()` e `forget()` lo riscrivono a ogni cambio di qualità.

Test da aggiungere: `painter(patched(code))` non contiene `hs_lit(`; `unpatched(patched(code)) == code`; entrambi gli ordini.

### 3. BLOCCANTE. L'accensione blocca il gioco per 4-6 s
`src/rendering/horizon_shadows.gd:68-86`, `src/rendering/horizon_field.gd:30-45, 78-98, 144-168`

Tutto gira in un solo fotogramma. Su lavapipe `build_ms` è 6099 la prima volta e circa 4100 le successive. Scomposizione in headless:

| Fase | ms |
|---|---|
| Suolo: 1.048.576 chiamate a `height_at` (il ciclo vuoto ne costa 379) | 1934 |
| Punti sulle 989 mesh (`get_faces`), a freddo | 1098 |
| Timbro di 4,0 milioni di punti, 15.545 istanze | circa 1980 |
| Mip | 167 |

La prima volta in Forward+ costa di più; probabilmente `get_faces` rilegge le mesh dalla scheda (non misurato).

Proposta, dalla più semplice:
1. **Suolo nativo:** `terrain.data.layered_to_image(TYPE_HEIGHT)` più `resize` a 1024 = 4,2 + 6,3 ms invece di 1934. Attenzione: così com'è differisce da `height_at` fino a 2,1 m vicino alle pareti. Probabilmente è lo sfasamento di mezzo metro fra vertici e centri dei pixel: allineare e ricontrollare prima di adottarlo.
2. **Occlusori precalcolati (consigliato):** il mondo nasce da dati fissi. Uno strumento salva, relativi al suolo, tetto, cima e base chioma (3 × 16 bit × 1024² = 6 MB prima della compressione; solo il 4% circa delle celle ha qualcosa). Al caricamento restano lettura e mip. Serve un'impronta dei JSON di layout, oggetti e arredo: se non coincide si ricostruisce, e un test in CI avvisa.
3. **Se resta a runtime:** `get_faces` e transform sul thread principale a fette di 2-3 ms; timbro e mip in `WorkerThreadPool`; accensione solo a campo pronto. Portare `SAMPLE_AREA` da 0,3 a circa 0,75 m² ridurrebbe i punti (una cella è 2,25 m²), da verificare sui buchi nei tetti.

Il riduttore dei mip può andare nel compute.

### 4. ALTO. Accendere mentre Wren è in casa dà un campo quasi senza edifici
`src/rendering/horizon_field.gd:57`

`InteriorVisits` nasconde sole, `Objects`, `Dressing`, erba e scogliere (`hollow_plains_world.gd:130-135`). `add_occluders` salta ciò che non è visibile nell'albero, e il campo non viene più rifatto. Nascondendo solo `Objects`, la prova perde 2510 occlusori su 15.545: tutte le case e gli alberi piazzati. Con tutto l'elenco sparisce quasi ogni occlusore.
Correzione: rimandare finché `is_indoors()` è vero, oppure guardare `visible` del nodo ignorando i contenitori di `_outdoors()`. Il precalcolo del punto 3 elimina il problema.
Il resto degli interni è a posto: il sole è nascosto e le stanze stanno a -400 m, sotto il suolo, quindi non lasciano ombra.

### 5. ALTO. Cose che si muovono impresse per sempre
`src/rendering/horizon_field.gd:52-75`

Entrano nel campo gli 8 abitanti di `VillageLife` (Smith, Headman, FarmGirl...), il carro a vela (6,8 m, con ruote, vela e timone) e, da controllare, le pale dei mulini se girano. Quando si spostano, resta un'ombra fantasma.
Correzione: saltare chi sta sotto `Skeleton3D` o `VillageLife`, e chi appartiene a `Machine`; per i mulini tenere il corpo e saltare le pale.

### 6. MEDIO. Non è un aggiornamento raro: lavora per il 73% dei fotogrammi
`src/rendering/horizon_shadow_map.gd:16-20, 82-104`

Con la giornata di 24 minuti e 60 fps: 20 aggiornamenti in 20 s, 874 fotogrammi su 1200 in calcolo o in dissolvenza. Durante la dissolvenza il terreno fa 6 letture di texture per pixel invece di 3.
Lo strumento di confronto aspetta `is_settled()` (`horizon_shadow_compare.gd:96`) e quindi misura sempre il caso migliore.
Correzione: portare `sun_threshold_deg` a 0,5-1 grado, dato che la dissolvenza copre il salto; calcolare fuori dal ramo `_blend < 1`; misurare anche con l'orologio acceso. Fermare tutto con sole nascosto o energia zero.

### 7. MEDIO. Qualità grafica
`src/rendering/horizon_shadows.gd:97-111`

- Nessun codice di `graphics_settings.gd` cambia la distanza delle ombre: cambiano solo atlante, filtro e sfocatura. `DayNightCycle._shadows` la scrive una volta al caricamento e `_process` la riprende correttamente: 190 m resta il valore ripristinato.
- La tecnica però non è collegata alla qualità BASSA e non è salvata nelle opzioni. Va deciso: in BASSA potrebbe convenire proprio lì, perché toglie draw call.
- Se in futuro qualcuno scrive proprio 60 m, il codice non se ne accorge (confronto per valore): accettabile.

### 8. MEDIO. Togliere e rimettere il mondo nell'albero rompe la tecnica
`src/rendering/horizon_shadow_map.gd:202-219`

Dopo `remove_child(mondo)` e `add_child(mondo)`: `is_enabled()` è vero, ma `hs_enabled` è falso e le texture sono nulle. Alla chiusura arrivano 11 errori di doppia liberazione (`_free_internal`), perché le liste di RID e `_rd` non vengono azzerate.
Oggi il gioco usa `change_scene_to_file` (`pause_menu.gd:111`), che distrugge il mondo: nessun errore in quel caso.
Correzione: svuotare le liste e mettere `_rd = null` in `_free_rd`; in `HorizonShadows._exit_tree` chiamare `_switch_off()`.

### 9. BASSO. Render su thread separato
`src/rendering/horizon_shadow_map.gd:82-84, 130-131, 213`

`_rd` viene assegnato per primo, mentre le texture arrivano dopo; e `_free_rd` può arrivare quando il nodo è già distrutto. Con il modello di thread attuale non succede. Bastano un flag `_ready_rd` scritto per ultimo e il controllo di validità di shader e pipeline.

### 10. BASSO. Tetti forati e oggetti bassi
`src/rendering/horizon_field.gd:11, 14-17`

- Al massimo 2000 punti per mesh, contati nello spazio locale: su una casa grande, con interni e muri, possono restare celle vuote. La scala dell'istanza non conta. Non ho una misura dei buchi.
- Sotto 1,2 m niente ombra oltre 60 m: covoni bassi, muretti e persone la perdono.

### 11. BASSO. Vicino la mappa si somma all'ombra di Godot
`src/rendering/horizon_shadow.gdshaderinc:35-36`

A meno di 40 m dalla camera l'occlusore lontano (oltre 25-55 m) viene scurito anche dalla mappa a celle di 1,5 m, sopra l'ombra nitida di Godot. Utile solo per chi Godot ha già smesso di disegnare (`SHADOW_RANGE` 220 m). Da guardare a vista: potrebbe impastare le ombre vicine.

### Strumento e documenti
- `horizon_shadow_compare.gd:101-107` misura solo la GPU. Il guadagno principale atteso è sulle draw call, quindi anche CPU: aggiungere `viewport_get_measured_render_time_cpu`, `RenderingServer.get_frame_setup_time_cpu()` e il tempo di fotogramma.
- `docs/TECNICHE.md`, voce "Ombre d'orizzonte": dice ancora "non agganciato al gioco" e "Terrain3D non provato".

## Far leggere la mappa a erba, foglie, corteccia, pietre e case

Nodi delle Hollow Plains visibili oltre 60 m (esclusi i soli proiettori d'ombra):

| Shader | Nodi | Materiali | Ha `light()` |
|---|---|---|---|
| storybook_leaves | 4061 | 3 | sì |
| storybook_bark | 2915 | 2 | sì |
| StandardMaterial3D | 2703 | 464 | no |
| kit_surface (case) | 2399 | 427 | no |
| storybook_grass | 2332 | 25 | sì |
| storybook_stone | 1739 | 11 | sì |
| storybook_cliff, soil, mesa | 797 | 11 | sì, da `storybook_ramp.gdshaderinc` |

### A. Consigliata per foglie, corteccia, erba, pietre e scogliere: modifica a runtime, zero file condivisi

`shader.code` si riscrive in memoria solo quando la tecnica è accesa e si ripristina quando si spegne. Il principio è quello di `ContactShadows.with_shade` (`contact_shadows.gd:112-128`).

1. Cinque texture e tre `vec4` globali, create con `RenderingServer.global_shader_parameter_add` prima di riscrivere gli shader, come `ContactShadows.declare()`. Così non serve registrare ogni materiale e `project.godot` non cambia.
2. In testa a `vertex()`: se non è il passaggio d'ombra e il vertice è oltre 40 m, `hs_value = hs_lit(posizione, skip, distanza)`; altrimenti 1. La lettura è per vertice, quindi nessuna lettura in più per pixel e nessuna per i vertici vicini.
3. In `light()`: `hs_seen = LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, hs_value) : ATTENUATION`, e `hs_seen` al posto di ogni `ATTENUATION`.
4. Dove la luce sta nell'include `storybook_ramp`, si sostituisce prima l'`#include` con il suo testo.

**Provato:** gli otto shader (leaves, bark, grass, stone, cliff, soil, mesa, litter) compilano su lavapipe con queste righe. Prototipo: `una cartella temporanea, non conservatap4.gd`. Non ho provato né la resa né il costo.

Punti di attenzione:
- `skip` diverso per tipo: circa 6 m per le foglie, altrimenti la chioma si mette in ombra da sola (sta dentro il proprio intervallo cima-base); circa 0 per erba e pietre.
- Su cliff e mesa, con pochi vertici larghi, leggere nel fragment.
- La sostituzione ricompila gli shader: farla durante il caricamento.
- Se un giorno si accende anche `ContactShadows`, le due modifiche vanno unite in un solo modulo che le ricompone, o si ripete il difetto 2.

Righe toccate se invece si preferisse modificare i file: `storybook_leaves.gdshader:44,88,98`, `storybook_bark.gdshader:48,122`, `storybook_grass.gdshader:58,127,135`, `storybook_stone.gdshader:41,81`, `storybook_ramp.gdshaderinc:8`.

### B. Case e StandardMaterial3D: due strade

`kit_surface.gdshader` usa la luce interna di Godot (Burley e GGX, riga 7) e non espone `ATTENUATION`.

- **B1, più pulita per le case:** aggiungere a runtime un `light()` che riproduce Burley e GGX, con `hs_seen` calcolato nel fragment. Un solo shader copre 427 materiali. Rischio: piccola differenza di resa anche vicino, solo da acceso. Va confrontata.
- **B2, più semplice, copre tutto:** un quad a schermo intero come `CloudShadows` (`storybook_cloud_shadows.gdshader:27-46`), che ricava il punto dalla profondità e moltiplica per la tinta d'ombra oltre 60 m. Nessuno shader da toccare. Limiti: scurisce anche la luce del cielo e le facce già in ombra, e può raddoppiare con A e con il terreno. Non si può riusare il quad delle nuvole, che si spegne con il sole basso, proprio quando le ombre lunghe servono.

Ordine suggerito: difetti 1 e 2, poi A, poi B1. B2 solo se il tempo non basta, e allora da sola, togliendo la modifica al terreno: in quel caso sparisce anche il conflitto con GroundMemory.
