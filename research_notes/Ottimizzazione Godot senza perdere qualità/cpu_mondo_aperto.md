# CPU e draw call nel mondo aperto (Godot 4.7, senza perdita di qualità visiva)

Nota di lavoro del ricercatore. Obiettivo: fatti con fonte su riduzione del tempo CPU per frame e dei draw call, senza perdere dettaglio visivo. Non ho modificato nessun file del gioco o del repo.

**Avvertenza sul metodo.** La maggior parte delle pagine ufficiali della documentazione Godot che ho aperto (MultiMesh, Visibility ranges, Occlusion culling, Background loading, Optimizing 3D performance) è arrivata al fetch senza il corpo dell'articolo: il contenuto restituito era solo navigazione e meta-descrizione. Per questo le cifre e le istruzioni operative sui punti chiave mancano e le segnalo come lacune, non le riempio dalla memoria. Ho superato di poco il budget di ricerca (circa 26 chiamate, contro le circa 15 indicate). Le lacune sono elencate in ogni sezione. Prima di decidere, conviene riaprire quelle pagine con un altro metodo (vedi "Prossimi passi").

**Vincolo di qualità.** Il progetto chiede parità di dettagli e di resa grafica. Ogni tecnica che cambia l'output (ombre a LOD più bassi, meno livelli LOD, impostor al posto di mesh vere, mesh più semplici) va considerata come modifica visiva e va verificata con screenshot prima e dopo. Le tecniche che restano identiche a parità di pixel sono quelle di organizzazione (batching, istanziazione, ordine di caricamento, aggiornamenti meno frequenti non visibili) e di codice.

---

## 1. Draw call, MultiMesh e costo per nodo in Godot 4.7

### Takeaway
La documentazione ufficiale raccomanda MultiMesh (e, sopra le migliaia di istanze, l'accesso diretto al RenderingServer) per grandi quantità di copie della stessa mesh. Non ho trovato cifre verificate di costo CPU per draw call o per nodo in Godot 4.7. Il dato del repo (sezione 3 del documento di ottimizzazione) è già la base: un MultiMesh per cella da 32 m, massimo 4 LOD per asset, niente culling per singola istanza.

### Cited Findings
- La pagina "Optimization using MultiMeshes" (Godot 4.4) dice, nella meta-descrizione, che per grandi numeri di istanze (nell'ordine delle migliaia) che devono essere elaborate di continuo "using servers directly is the recommended optimization" — [Godot docs 4.4, using_multimesh](https://docs.godotengine.org/en/4.4/tutorials/performance/using_multimesh.html) (solo meta-descrizione letta; il corpo non è stato estratto)
- La pagina "Optimizing 3D performance" (4.8) elenca, nel suo indice, le voci "Using MultiMeshInstance3D", "Mesh level of detail (LOD)", "Visibility ranges (HLOD)", "Occlusion culling", "Resolution scaling", "Variable rate shading", "3D lights and shadows" — [Godot docs 4.8, optimizing_3d_performance](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html) (dal menu, non dal corpo)
- Il frustum culling è automatico: "Godot will automatically perform view frustum culling in order to prevent rendering objects that are outside the viewport." — [Godot docs 4.8, optimizing_3d_performance](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html) (meta-descrizione)
- Secondo la doc del repo (sezione 3, citando la doc dell'instancer di Terrain3D 1.2.0): un MultiMesh per cella da 32 m; il culling agisce per cella e non per singola istanza; una sola mesh per MultiMesh; materiale alpha scissor invece di alpha blend, per evitare il disegno da dietro a davanti. — [docs/tech/ottimizzazione-godot-gtx1660.md, §3](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md). Fonte interna, non verificata in questa sessione.

### Inferences
- Il numero di draw call per la vegetazione dipende dal numero di celle attive per tipo di mesh per LOD (fino a 4 LOD per asset). Ridurre le celle visibili o il numero di tipi di mesh riduce i draw call più di qualsiasi ottimizzazione per singolo nodo.
- Senza una misura del tempo di render e del tempo CPU del Profiler, non si può dire se il collo di bottiglia è nei draw call o nelle chiamate di script. Il Profiler e il Monitor di Godot sono il primo passo (vedi §5).

### Gaps
- Costo CPU per draw call e per nodo in Godot 4.7: nessuna cifra trovata. La pagina MultiMesh non è stata letta nel corpo.
- Confronto numerico "instancing contro molti nodi" in Godot 4.x: non trovato.
- Il limite di 4 LOD e il comportamento "per cella" della doc Terrain3D non sono stati verificati sulla pagina di Terrain3D. La pagina tips (sotto) rimanda a una pagina "Performance Tips" separata, che non ho aperto.

---

## 2. Visibility range, HLOD e impostor senza pop-in

### Takeaway
Godot 4 ha i visibility range (begin/end, con margine e fade) e la documentazione li presenta come strumento per le scene grandi e complesse, con la voce "Visibility ranges (HLOD)". Non ho ottenuto il corpo della pagina, quindi non posso confermare le modalità di fade, la gerarchia tra parent e child, né gli avvisi sul pop-in. Le tecniche di impostor senza pop-in restano non verificate in questa sessione.

### Cited Findings
- La documentazione dei visibility range dice, nella meta-descrizione, che sono "another tool to improve performance in large, complex 3D scenes" — [Godot docs 4.8, visibility_ranges](https://docs.godotengine.org/en/4.8/tutorials/3d/visibility_ranges.html) (solo meta-descrizione letta)
- La doc del repo (sezione 4) dice di usare il visibility range per HLOD di edifici e rovine, con margine e fade, e per spegnere le particelle oltre 40-60 m (valori da misurare); e che il cambio LOD dell'instancer per cella produce pop-in se i LOD sono molto diversi, quindi serve silhouette simile e un ultimo LOD come billboard — [docs/tech/ottimizzazione-godot-gtx1660.md, §3-§4](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md). Fonte interna.
- La doc del repo indica impostor oltre 60 m e visibilità a 150 m (§5.5, non riletta qui).

### Inferences
- Per evitare pop-in visibile, il meccanismo da verificare è il fade con margine, non il solo cambio netto di LOD. Questo va confermato sulla pagina di visibility range (corpo non letto).
- Un impostor a billboard cambia il pixel rispetto alla mesh vera: per la regola di parità, va confrontato con screenshot a distanza fissa, con la stessa inquadratura, e con la mesh a LOD0 come riferimento.

### Gaps
- Modalità di fade (self, dependencies, disabled) e significato dei margini in Godot 4.7: non verificati.
- Tecniche di transizione dithered o cross-fade tra impostor e mesh: nessuna fonte letta.
- Known pop-in artifacts da evitare: solo i punti della doc del repo (silhouette molto diverse, LOD per cella). Nessuna fonte esterna letta.

---

## 3. Occlusion culling in Godot (OccluderInstance3D) e costo

### Takeaway
Non ho ottenuto il corpo della pagina sull'occlusion culling. La doc del repo (§4) dice che nelle aree aperte serve poco e che gli OccluderInstance3D non vanno spostati a runtime, perché la ricostruzione del BVH è costosa sulla CPU. Questo dato va confermato dalla fonte ufficiale.

### Cited Findings
- La pagina ufficiale "Occlusion culling" esiste nelle versioni 4.4, 4.7 e 4.8 — [Godot docs 4.8, occlusion_culling](https://docs.godotengine.org/en/4.8/tutorials/3d/occlusion_culling.html) (solo meta-descrizione letta: "the advantages and pitfalls of occlusion culling")
- La doc del repo (§4) dice: nelle Stillmere aperte serve poco, spesso serve aggiungere muri; usarlo per interni (miniera, sala di Cedar Deep); non spostare mai OccluderInstance3D a runtime (ricostruzione BVH sulla CPU, stutter); bakeli nella scena. — [docs/tech/ottimizzazione-godot-gtx1660.md, §4](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md). Fonte interna.

### Inferences
- Il culling per occlusione è un costo CPU fisso per frame. In un esterno aperto il guadagno è probabilmente basso e il costo non nullo: va misurato con e senza occluder nella scena di prova.
- Gli occluder vanno baked una volta; non sono una leva di qualità visiva (non cambiano il pixel finale se configurati bene), quindi sono compatibili con il vincolo di parità.

### Gaps
- Costo CPU dell'occlusione in Godot 4.7 in ms: non trovato.
- Regole di bake e avvertenze ufficiali: non lette.

---

## 4. Streaming a chunk, caricamento con thread e hitch

### Takeaway
La documentazione ufficiale sul caricamento in background (`ResourceLoader.load_threaded_request`) esiste, ed è pensata per i loading screen. Dai thread di forum emergono segnalazioni di stallo e di blocco del thread principale, ma ho letto solo i titoli. Il punto da verificare sul progetto è che l'istanziazione dei nodi resta sul thread principale: il caricamento in thread non elimina l'hitch da `add_child`.

### Cited Findings
- La pagina "Background loading" descrive il caricamento asincrono, ad esempio per un loading screen con progresso al cambio di livello — [Godot docs 4.4, background_loading](https://docs.godotengine.org/en/4.4/tutorials/io/background_loading.html) (solo meta-descrizione letta)
- Thread di forum con titoli "Background Loading Stalls/Stuck" e "Background Loading freezing main thread" segnalano stalli del caricamento in background e blocchi del thread principale — [Forum, t/104045](https://forum.godotengine.org/t/background-loading-stalls-stuck/104045) e [Forum, t/54782](https://forum.godotengine.org/t/background-loading-freezing-main-thread/54782). Solo titoli letti: il contenuto e le cause non sono verificati.
- Il repo (§4) raccomanda `load_threaded_request` con `call_deferred` per aggiungere i nodi, e dice che i mondi a tile caricate on demand sono il consiglio ufficiale di Godot. — [docs/tech/ottimizzazione-godot-gtx1660.md, §4](/home/user/GameStudio/docs/tech/ottimizzazione-godot-gtx1660.md). La seconda affermazione (consiglio ufficiale) non è stata verificata in questa sessione.

### Inferences
- L'hitch da streaming viene di solito dall'istanziazione dei nodi e dei MultiMesh sul thread principale, più che dal caricamento dei file. Per questo conviene misurare separatamente il tempo di `instantiate` e di `add_child`.
- Il progetto dispone già di un Terrain3D con collisione a raggio fisso: la nota E-51 (nel registro errori) riporta che la collisione del terreno è stata estesa a tutta la terra. Questo può aumentare il costo fisico sul thread principale. È un'ipotesi da misurare, non una conclusione.
- La chiamata `WorkerThreadPool` e i thread di Godot sono coperti da una skill dedicata (`multithreading`), non da questa ricerca.

### Gaps
- Corpo della doc Background loading (regole su thread, caveat, lettura di `get_resource`): non letto.
- Casi di studio di open world in Godot o Unity con streaming e dettaglio conservato, con fonti: non trovati in questa sessione. Non ho fatto la ricerca dedicata.
- Dati su quanto costa, in ms, il solo `add_child` di un MultiMesh o di un gruppo di nodi: non trovati.

---

## 5. Pitfall di GDScript a scala e come misurarli

### Takeaway
La fonte più solida è un articolo ufficiale del 2020 (pre-Godot 4) che misura le istruzioni tipizzate: tipizzare il codice può ridurre il tempo delle operazioni e delle chiamate a funzioni native. Un test del 2024 su Vector2 conferma il vantaggio su Godot 4 con un numero ridotto di misure. Non ho trovato fonti su allocazioni per frame, segnali nei cicli caldi, né sul Profiler integrato.

### Cited Findings
- L'articolo ufficiale sulle istruzioni tipizzate (ottobre 2020, pre-Godot 4) riporta, in build di debug: operazioni più veloci del 25-50%, chiamate a funzioni di classi native fino al 70-80% più veloci (argomenti non pre-validati) e fino al 120-150% (argomenti pre-validati); le istruzioni tipizzate sono "consistently faster in all tests" — [Godot, typed instructions](https://godotengine.org/article/gdscript-progress-report-typed-instructions). Il testo avverte che l'articolo è datato e che la build di release dovrebbe andare meglio.
- Test di Beep Blog (2024, un solo run informale, M2 Max): distanza tra Vector2 con 10^9 iterazioni, Debug 24.980 ms non tipizzato contro 11.238 ms tipizzato (-55%); Release 14.728 ms contro 6.057 ms (-58,8%) — [beep.blog, GDScript typing](https://beep.blog/2024-02-14-gdscript-typing). Il codice del test è indicato su GitHub (cariad/gdscript-typed-performance); non l'ho aperto.

### Inferences
- Per il gioco, la prima mossa a basso rischio è tipizzare (`var x: float`, parametri e ritorni) il codice che gira ogni frame: ground-following dei paesani, controllo delle creature, ricerca dei vicini. Questo non cambia il risultato visivo.
- Un ciclo su centinaia di creature con segnali o allocazioni per frame costa più della tipizzazione. Va misurato, non assunto.

### Gaps
- Costo di segnali nei cicli caldi, di allocazioni per frame (array e dizionari nuovi, stringhe), di `get_node` per frame: nessuna fonte letta.
- Uso del Profiler e dei Monitor di Godot 4.7: nessuna fonte letta. Da fare con la documentazione ufficiale del profiler.

---

## 6. Folle e NPC lontani: animazione a LOD e vertex animation texture (VAT)

### Takeaway
Esiste un add-on per Godot e un add-on Blender (OpenVAT) che porta le animazioni in una texture di vertici e usa un nodo `OpenVATMultiMeshInstance3D` per le istanze animate. Non ho trovato cifre di prestazioni né limiti (numero di frame, dimensione della texture, ossa). Sono fonti di terze parti.

### Cited Findings
- Il forum di Godot annuncia OpenVAT per Godot: un nodo `OpenVATMultiMeshInstance3D` per istanze animate, con import automatico della configurazione e supporto per shader visivi — [Forum Godot, OpenVAT for Godot](https://forum.godotengine.org/t/openvat-for-godot-animated-multimeshinstance3d-using-vertex-animation-textures/139440). Nessuna cifra di prestazioni nella pagina.
- Il componente Blender OpenVAT codifica l'animazione in vertex animation texture per uso in tempo reale — [Blender Extensions, OpenVAT](https://extensions.blender.org/add-ons/openvat/) e [Digital Production, 2025-07-01](https://digitalproduction.com/2025/07/01/openvat-adds-vat-encoding-to-blender-real-time-asset-ready.md). Fonti di terze parti.
- Lo stesso forum ha un thread su un'implementazione VAT per Godot con richieste di aiuto (t/59028), non letto nel dettaglio — [Forum Godot](https://forum.godotengine.org/t/looking-for-help-implementing-a-vat-animation/59028).

### Inferences
- Per i paesani lontani, la VAT elimina l'AnimationPlayer per istanza. Il guadagno CPU è probabile ma va misurato su una folla reale. La VAT non è neutra: l'animazione è campionata e può perdere la fusione tra clip (blend) e la reazione al terreno, quindi per i paesani vicini conviene tenere lo scheletro.
- Il criterio di parità vale: l'animazione VAT deve essere confrontata con il riferimento a LOD0 su un ciclo completo.

### Gaps
- Costo di AnimationPlayer per istanza in Godot 4.7: nessuna fonte.
- Limiti della VAT (numero di frame, dimensione della texture, precisione, ossa per istanza): non trovati.
- Strategie di skip dell'aggiornamento per distanza (per esempio aggiornare il controllo ogni N frame): nessuna fonte letta; è un'inferenza di progetto.

---

## 7. Terrain3D: impostazioni di prestazione e dettaglio visivo

### Takeaway
La pagina "tips" di Terrain3D contiene pochi dati di prestazione. Dà un'indicazione utile sulle luci direzionali (cambiarne il numero visibile può causare una ricompilazione dello shader) e sul disegno dei dati di terreno in blocco. Nulla su LOD, distanza di collisione o vertex spacing in termini di costo. Quelle informazioni sono nella pagina "Performance Tips", che non ho aperto.

### Cited Findings
- Il frustum culling del terreno è a più mesh: "half can be culled if the camera is near the ground" — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)
- Cambiare il numero di DirectionalLight3D visibili "will likely cause a shader recompile"; la pagina suggerisce di portare l'energia della luce a 0 con un tween invece di spegnerla — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)
- Per modifiche grandi ai dati di terreno, si consiglia di editare le mappe direttamente e chiamare `update_maps()` una volta, invece di molte chiamate `set_pixel()`, che controllano limiti a ogni chiamata — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)
- Disattivare il backface culling del terreno (`cull_disabled`) per evitare il sole che passa attraverso il terreno "will cost some performance"; l'alternativa è `cast_shadows` double sided, senza costo indicato — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)
- Vertex spacing grande (es. 10) è una scelta estetica per il look low-poly, senza effetto di prestazione dichiarato — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)
- La pagina invita a misurare il costo dei rami nello shader con un contatore FPS: "Sometimes it's faster to always calculate than it is to branch." — [Terrain3D tips](https://terrain3d.readthedocs.io/en/latest/docs/tips.html)

### Inferences
- Il punto sulle luci è il più concreto e compatibile con la parità: tenere fisso il numero di luci direzionali visibili e portare l'energia a zero per spegnerle senza ricompilare lo shader. Va verificato che le ombre non cambino in modo visibile.
- Il `set_pixel` in un ciclo è un costo da evitare solo se il progetto fa modifiche di terreno a runtime. Non risulta che lo faccia.

### Gaps
- LOD, distanza di collisione e costo di vertex spacing in ms per Terrain3D: non trovati. La pagina "Performance Tips" va aperta.
- Confronto a dettaglio visivo uguale: non trovato.

---

## Risposte alle domande chiave

1. **Costo CPU per draw call e per nodo in Godot 4.7, e cosa lo riduce.** Non trovato con fonte. Riduttori con fonte: MultiMesh per le ripetizioni; alpha scissor invece di alpha blend (doc del repo §3). Da misurare con il Profiler.
2. **Impostor senza pop-in e artefatti da evitare.** Solo fonti interne: LOD con silhouette simili, fade con margine (visibility range), ultimo LOD come billboard, impostor oltre 60 m. Nessuna fonte esterna con tecnica provata. Non verificato.
3. **Come altri giochi Godot o Unity mantengono il dettaglio con lo streaming.** Non ricercato con profondità in questa sessione. Gap da coprire.
4. **Pattern GDScript che costano a scala e come misurarli.** Tipizzazione: fonti con numeri (2020 ufficiale, 2024 Beep Blog). Segnali, allocazioni, Profiler: gap.

## Prossimi passi consigliati

- Riaprire le pagine ufficiali (MultiMesh, Visibility ranges, Occlusion culling, Background loading, Optimizing 3D performance) con una ricerca mirata sul testo della sezione o tramite il sorgente del rst su GitHub, perché il fetch qui ha restituito solo navigazione.
- Aprire la pagina "Performance Tips" di Terrain3D.
- Fare una ricerca dedicata su casi di studio di open world in Godot con streaming (per esempio demo pubbliche e talk) e su Unity HLOD e impostor.
- Misurare nel progetto: Profiler (CPU, ms per frame), tempo di `add_child` durante lo streaming, numero di draw call con i Monitor, e con screenshot prima e dopo ogni modifica per il vincolo di parità.
