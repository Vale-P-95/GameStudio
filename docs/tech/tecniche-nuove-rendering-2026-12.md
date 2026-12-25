# Tecniche nuove per grafica e fluidità, dicembre 2026

Cosa fanno gli altri motori e i giochi pubblicati che Godot non fa, che cosa ci conviene scrivere da soli e in che ordine.
Riferimento: Pianure in QHD sulla GTX 1660 Super, borgo dall'alto 23,5 ms, obiettivo 16,7 ms, senza perdere nulla nell'immagine.

I numeri sono di tre tipi: **misurato da noi** sul PC, **pubblicato** da altri sul loro hardware, **stimato** da me partendo dai primi due.
Finché una voce non è misurata sul PC, il guadagno è una stima.

## Classifica

| # | Tecnica | Da dove viene | Guadagno in QHD | Effetto sull'immagine | Rischio | Lavoro | Stato |
|---|---|---|---|---|---|---|---|
| 1 | **Ombra del sole con metà letture e la stessa morbidezza** | GPU Gems 2, cap. 17; sorgente di Godot | **misurato** 0,6–1,4 ms con 8 letture | identica a occhio, ferma e in movimento (differenza media 0,14 su 255) | basso: un'impostazione, si torna indietro con una riga | fatto | **nel gioco** (PR 642) |
| 2 | **Memoria del suolo già dipinto** | Unreal (Runtime Virtual Texture), Battlefield 3, Far Cry 4 | **misurato** 1,4–2,4 ms dall'alto, 0 a piedi | uguale a occhio: differenza media 0,8 su 255, nitidezza 99–100% | medio: circa 680 MB di memoria video | fatto il prototipo | misurata, spenta |
| 3 | **Ombre lontane aggiornate a turno** | Unity HDRP, Cyberpunk 2077, Insomniac | stimato 0,7–1 ms | piccoli scatti nelle ombre lontane che si muovono | medio-alto: Godot compilato da noi | 3–4 sessioni | rimandata |
| 4 | **Erba scelta dalla scheda grafica** | Ghost of Tsushima | da stimare dopo la misura per parti in QHD | uguale, o più erba a parità di costo | medio | 3 sessioni | rimandata |
| 5 | **Precisione di calcolo adattiva** (VRS guidato dal contenuto) | Gears 5, Unreal, NVIDIA Adaptive Shading | **misurato** 0: sul PC la mappa non toglie nulla | differenze sotto la soglia dell'occhio, regolabile | basso: si spegne con un interruttore | fatto il prototipo | accantonata |
| 6 | **Ombre di contatto nello spazio schermo** (sezione 6) | Bend Studio (Days Gone) | costa, non guadagna: stimato 0,7–1,3 ms | **migliora** l'erba, che oggi non fa ombra; quasi nulla per stivali e sassi vicini | medio: sfarfallio da vicino | fatto il prototipo | **prototipo 5**, spento |
| 7 | **Risoluzione dinamica** | Unreal, Unity | quanto serve | perde nitidezza nei momenti pesanti | medio: in Godot ogni cambio dà uno scatto | 2 sessioni | sconsigliata, solo rete di sicurezza |
| 8 | **Bordi pieni, colori su un quarto dei punti** (sezione 8) | checkerboard di Battlefield 1 e Rainbow Six Siege, upscaler temporali di Unreal | da misurare: la mappa dei costi ha la riga | più vicina al nativo dell'FSR 2 a parità di pixel, ma più morbida del nativo | medio: cambia chi disegna la scena | fatto il prototipo | **prototipo 4**, spento |
| 9 | **Luce del cielo che sa che cosa la copre** (sezione 9) | GTAO di Activision, visibility bitmask | costa: 1,1-1,9 ms la prima versione, la seconda da misurare | **migliora**: incavi scuri e ombre viola-blu come nelle tavole | medio: usa una texture interna del motore | fatto il prototipo | spento, da vedere e misurare |

Le voci 2 e 5 si sommano solo in parte: agiscono entrambe sul costo per pixel del terreno.

## Classifica: fisica ed effetti

Stessa regola: ciò che altri motori hanno e Godot no, ordinato per quanto si nota in gioco rispetto a quanto costa.
I costi sono **stime** finché non li misuriamo sul PC.

| # | Tecnica | Da dove viene | Che cosa si vede | Costo in QHD | Lavoro | Stato |
|---|---|---|---|---|---|---|
| A | **Terreno che sente chi passa** (I-129): l'erba si apre, resta calpestata, si rialza e risponde ai colpi d'ala | God of War, Horizon, Ghost of Tsushima | Wren e le creature toccano davvero il prato; una creatura nascosta si tradisce | stimato sotto 0,2 ms: una griglia di 256 × 256 punti e una lettura per vertice | fatto il prototipo | **prototipo 3** |
| B | **Impronte e solchi su neve e fango** (I-128) | Horizon Frozen Wilds, God of War | le tracce restano dietro ai passi, si possono seguire | piccolo: usa la stessa griglia di A, letta dal terreno | fatto il prototipo | **prototipo 6**, spento |
| C | **Fumo e polvere illuminati da sei lati** | Unity VFX Graph (six-way lighting), Unreal | il fumo dei camini e delle esplosioni prende luce e ombra dal sole vero invece di restare piatto | quasi nullo: due letture in più per pixel di fumo | fatto il prototipo | **prototipo 7**, spento |
| D | **Particelle che rimbalzano su ciò che si vede** | Unity VFX Graph, Unreal Niagara (urto sulla profondità) | scintille, foglie e pioggia si fermano su muri e rocce senza preparare volumi a mano | piccolo, solo per le particelle accese | 1–2 sessioni | da fare |
| E | **Stoffa calcolata a piccoli passi sulla scheda grafica** (XPBD) | Macklin e altri, "Small Steps"; Unreal Chaos Cloth | mantelli, bandiere e vele con pieghe vere | da misurare | 3 sessioni | dopo, il mantello attuale regge |
| F | **Fumo e acqua come fluido** in un piccolo volume | Unreal Niagara Fluids | nebbia che si apre al passaggio | alto: diversi millisecondi sulla nostra scheda | 4 sessioni | sconsigliata ora |

A e B dividono la stessa griglia: fatta la prima, la seconda costa metà.

## Misure sul PC, 24/12/2026

GTX 1660 Super, QHD, PR 638 (0d6976f1), millisecondi medi della scheda su tre giri. Fra due misure uguali il rumore è circa 0,8 ms.

| Vista | Oggi | Suolo, completa | Suolo, leggera | Ombra a 4 letture |
|---|---|---|---|---|
| arrivo | 17,09 | 17,43 | 17,09 | 15,58 |
| borgo | 19,79 | 19,96 | 19,78 | 18,55 |
| borgo_alto | 24,90 | 23,11 | 23,46 | 23,15 |
| piazza_alto | 23,87 | 21,68 | 21,48 | 22,16 |

- **Corsa**, 95° percentile, oggi → suolo completa: arrivo 18,09 → 18,17; borgo 20,44 → 20,74; borgo_alto 25,26 → 23,90; piazza_alto 27,70 → 24,27.
  Dipingere le strisce nuove non crea picchi, e dall'alto li abbassa.
- **Memoria video**: 1969 MB oggi, 2823 completa, 2652 leggera. Picco della scheda 4667 MB su 6144. Stillmere sta già a 4,5–5 GB: lì non va accesa
  senza la compressione BC7.
- **Precisione adattiva**: sul PC la mappa resta tutta a piena precisione. Nel disegno software la stessa mappa risparmiava l'11–27%, quindi c'è un
  difetto non cercato: anche corretta, agirebbe quasi solo sul cielo.
- **Conclusione**: la memoria del suolo aiuta solo dall'alto, e in gioco si sta quasi sempre a piedi. Resta spenta finché non serve per una vista
  precisa. Accesa solo in Floe, ad alta qualità, per il campo visto dal ciglio (16,06 → 17,31 ms sul main; misura con la memoria nella PR). L'ombra del sole vale in tutte le viste: è la voce 1.

## 1. Ombra del sole

Il bordo morbido dell'ombra si ottiene leggendo la mappa delle ombre in più punti attorno al pixel. Godot non cambia solo il numero di letture:
a qualità alta le sparge su un cerchio largo 3, a qualità media su uno largo 2. Per questo abbassare la qualità, da solo, cambia l'ombra. Se si
compensa la larghezza (`sun_shadow_blur` da 1,6 a 2,4) resta lo stesso bordo con metà delle letture.

- Provato su `borgo` a 1920×1080, contro le 16 letture di oggi: con 8 la differenza media è 0,14 su 255 e lo 0,2% dei pixel si scosta di oltre 8;
  con 4 è 0,37 e l'1,3%, e da vicino si vede la grana. Quindi 8.
- Con la camera che avanza lo sfarfallio aggiunto è 0,12 contro 7,8 del movimento stesso.
- Vale per Pianure, Stillmere, Narrows e Floe. Cedar Deep, Scrivenhold ed Eight Vales leggevano già 8 punti e restano come sono.
- Misurato sul PC in QHD, ms medi con 16 / 8 / 4 letture: arrivo 17,34 / 16,13 / 15,39; borgo 19,57 / 18,96 / 18,66; borgo_alto
  25,32 / 23,95 / 23,65; piazza_alto 24,05 / 22,69 / 22,82. Scendere a 4 aggiungerebbe poco e porta la grana.
- Confronto: `production/qa/evidence/tecniche-rendering/ombra-del-sole.jpg`.
- L'ombra che salta le letture dove non serve, con un Godot compilato da noi, resta possibile ma ora vale meno: rimandata.

## 2. Memoria del suolo

Il terreno è la voce più pesante delle Pianure (misurato: 5–6 ms in 1080p). A ogni pixel e a ogni fotogramma rimescola fino a quattro
gruppi di texture. Quel miscuglio però non cambia mai: è sempre lo stesso prato e la stessa strada. Il prototipo lo dipinge una volta
sola, visto dall'alto, in tre anelli attorno alla camera (48, 96 e 192 m), e poi lo rilegge. Camminando dipinge solo le strisce nuove.

- Codice: `src/rendering/ground_memory.gd` e `ground_memory_code.gd`. Lo shader che dipinge è ricavato al volo da quello di Terrain3D,
  quindi il risultato è lo stesso anche se il plugin o le texture cambiano. Se una riga attesa manca, il terreno torna a disegnarsi come oggi.
- Sotto i 20 m, sui pendii ripidi e dove la memoria non è ancora pronta, il terreno si disegna come oggi: nessun pop-in possibile.
- Colori delle chiazze, sentieri, solchi, luce a tre toni e dettaglio vicino restano calcolati al pixel, non sono toccati.
- Costo: circa 680 MB di memoria video (calcolati; oggi le Pianure ne usano circa 2 GB su 6) e al massimo 12 riquadri dipinti per fotogramma.
  La prima versione ne chiedeva 1 GB: tolto l'anello più vicino e messo in comune l'aspetto lontano, sul borgo la differenza dall'originale
  resta la stessa. Una compressione BC7 fatta dalla scheda, come in Unreal, la porterebbe a circa 170 MB: è il passo successivo se il
  guadagno in millisecondi c'è, e prima di proporre di accenderla.
- Provata sulle Pianure vere (borgo dall'alto, 1280×720): differenza media 0,8 livelli su 255, l'1,2% dei pixel si scosta di oltre 8, solo nella
  grana del prato e della terra. Confronto: `production/qa/evidence/tecniche-rendering/memoria-del-suolo.jpg`. Immagini fatte senza filtro
  anisotropico, che il disegno software non regge: il confronto definitivo è quello del PC in QHD.
- Limite, visto nella vista `arrivo`: a piedi l'erba copre quasi tutto il suolo e quello scoperto è spesso entro i 20 m. Il guadagno sta nelle viste
  dall'alto, nelle piazze e sulle strade, che sono anche quelle oltre i 16,7 ms.

## 5. Precisione adattiva

La scheda può calcolare un colore ogni 2×2 pixel nelle zone piatte o in ombra e uno per pixel dove c'è dettaglio; i contorni delle forme
restano a piena risoluzione. Godot sa usarlo solo con una maschera fissa o per la realtà virtuale. Il prototipo costruisce la maschera a ogni
fotogramma guardando quello precedente, riproiettato, e rimette tutto a piena precisione dove l'immagine è appena comparsa.

- Codice: `src/rendering/adaptive_shading.gd` e `.glsl`. Tre manopole: soglia, chiarore minimo, giro di controllo.
- Il cloud non ha questa funzione della scheda: qui si vedono solo la mappa e una simulazione del risultato.
- **Risultato sulle Pianure (borgo dall'alto, 1280×720): si risparmia solo l'11% dei colori**, quasi tutti nel cielo e nel prato lontano, che
  costano già poco. Il nostro stile ha pennellate e fili d'erba ovunque, quindi l'83% dei riquadri resta a piena precisione anche alzando la
  soglia (0,01: 9%; 0,02: 11%; 0,03: 12%). Nella vista `arrivo` si sale al 27%, ma è tutto cielo. In QHD il risparmio può salire, perché lo stesso dettaglio copre più pixel, ma non
  arriveremo ai guadagni pubblicati per altri giochi. Per questo la voce è scesa nella classifica.

## 6. Ombre di contatto

`ContactShadows` calcola le ombre dopo la profondità e prima dei colori, e gli shader la leggono nella `light()`. La strada più semplice, scurire
l'immagine finita, è scartata: un muro già in ombra passava da 171 a 117 e la lampada si spegneva a metà. Con la strada scelta la differenza lì è 0.
Immagini: `production/qa/evidence/tecniche-rendering/ombre-di-contatto.jpg`.

**Per accenderla** servono la variabile globale `contact_shade_map` (sampler2D) in `project.godot` e, nelle `light()` di `storybook_grass`,
`storybook_ramp.gdshaderinc`, `terrain_quality.gd` e `creature_paint.gdshaderinc`:
`float seen = ATTENUATION * contact_shade(FRAGCOORD.xy, VIEWPORT_SIZE, LIGHT_IS_DIRECTIONAL);`, con `seen` al posto di `ATTENUATION`.
Costo: al massimo 3,8 letture di profondità per pixel con 48 passi, 2,9 con 24. Prima di adottarla vanno misurati i ms e risolto lo sfarfallio dei fili.

## 8. Bordi pieni, colori su un quarto dei punti

In QHD circa l'80% del tempo cresce con i pixel (stima dalle misure di Floe in 1080p e QHD): il guadagno grosso sta nel calcolare meno colori.
`SplitShading` (`src/rendering/split_shading.gd`, `split_shading_eye.gd`, `split_shading.glsl`) disegna la terra in un'immagine con metà dei pixel
per lato e quattro punti di bordo per pixel, cioè un punto per ogni pixel dello schermo. I bordi e i fili d'erba restano a piena risoluzione, i colori
sono un quarto. Un calcolo ricompone l'immagine intera da quei punti e dai fotogrammi precedenti, ciascuno guardato da un quarto di pixel più in là.
Toni, bagliore e interfaccia lavorano poi sull'immagine intera, che l'FSR 1 e il disegno ridotto di Godot non fanno.

Si accende aggiungendo il nodo sotto la vista della terra e si spegne togliendolo. La camera del gioco resta la stessa. Nel gioco non è acceso.

**Qualità**, disegno software a 1280 × 720, Pianure a mezzogiorno. Errore medio su 255 verso lo stesso fotogramma disegnato con 16 punti per pixel:

| Prova | Nativo con bordi 4x | Bordi e colori separati | FSR 2 di Godot, metà pixel per lato |
|---|---|---|---|
| arrivo, camera ferma, erba al vento | 2,59 | 3,44–3,51 | 4,99 |
| borgo, camera che gira di 0,35 gradi e cammina di 6 cm a fotogramma | 3,24 | 4,66–4,71 | 6,26 |

Ritagli del borgo in movimento: `production/qa/evidence/tecniche-rendering/bordi-e-colori-separati.jpg`.

- **Limite**: l'immagine è più morbida. La differenza fra pixel vicini è il 70–77% del riferimento, contro il 108–113% del nativo, che però ne ha di troppa
  perché frigge. Non è quindi "identica": va giudicata da Valerio prima di entrare.
- Il nativo del confronto ha i bordi 4x e non i 2x del gioco, perché la scheda software non sa fare i 2x: sul PC il distacco reale può essere minore.
- **Non ancora provato**: Wren e creature in movimento (il calcolo segue la camera, non i corpi: dovrebbero ricadere sul solo fotogramma attuale),
  sfocatura di campo, esposizione automatica, scatti di camera, altre terre. Otto fotogrammi per prova, non una corsa.
- **Da non sommare** all'FSR 2: fanno lo stesso mestiere. Se rende, è un'alternativa per il gradino medio della qualità automatica.
- Regolazioni: `patience` (fotogrammi raccolti), `leeway` (quanto il passato può scostarsi), `reach` (portata di un punto: meno è più nitido e più mosso).

## 9. Luce del cielo che sa che cosa la copre

**I tre punti che appiattiscono le terre**, dal confronto fra le viste del gioco e le tavole approvate (servono al controllo generale):

1. Manca il buio morbido sotto gronde e chiome e ai piedi dei muri: all'aperto non c'è occlusione, tolta a dicembre perché costava 2,35 ms.
2. Luce e ombra hanno la stessa tinta. Nelle tavole il sole è caldo e l'ombra viola-blu. Causa: in Hollow Plains la luce d'ambiente è (0,73; 0,66; 0,58) a
   0,57, un solo colore caldo. Rendere più scure le tinte d'ombra degli shader non cambia quasi nulla; spegnendo l'ambiente la profondità torna subito.
3. Erba e chiome sono masse uniformi, senza ciuffi in luce e in ombra. **Ancora aperto:** questa tecnica dà un po' di corpo all'erba vicina, non a quella lontana.

`SkyShade` lavora sui primi due. Prima dei colori calcola quanto cielo è coperto, lo scrive nella texture che il motore riserva alla propria occlusione
(`rb_ssao`) e accende l'interruttore solo per la durata di quel disegno: il motore ha già deciso di non calcolare la sua. Negli stessi istanti la luce
d'ambiente vira al viola-blu, poi torna com'era. Se un aggiornamento di Godot cambia quel nome, il buio sparisce: va ricontrollato a ogni cambio di versione.
Immagini: `production/qa/evidence/tecniche-rendering/luce-del-cielo.jpg`.

La prima versione dava al motore anche la luce rimbalzata (`rb_ssil`). Sul PC costava 1,1-1,9 ms in QHD, e la differenza fra una e due passate di ricerca
(0,2-0,65 ms) spiega solo una parte del costo. Per questo la riscrittura toglie la seconda immagine a piena grandezza e la copia del fotogramma precedente.
La vista `borgo_alto` in 1080p è già a 17,02 ms senza la tecnica, sopra i 16,7: lì serve anche un risparmio altrove, come la memoria del suolo.

## A. Terreno che sente chi passa

Oggi l'erba ondeggia nel vento ma i corpi ci passano dentro. Il prototipo tiene attorno alla camera un quadrato di terreno di 40 m, diviso in
256 × 256 punti. Ogni punto è un ciuffo su una molla: un corpo lo sposta di lato e in avanti, un colpo d'ala lo scuote come un anello d'aria,
poi oscilla e torna su. Dove si è camminato l'erba resta piegata lungo il passaggio e si raddrizza in una decina di secondi. Il calcolo sta sulla
scheda grafica e costa uguale con un filo d'erba o con un milione; i fili leggono la griglia una volta per vertice.

- Codice: `src/rendering/touch_field.gd` e `.glsl`. `touch(corpo, raggio)` per Wren e le creature, `gust(punto, raggio, forza)` per i colpi.
- Lo shader dell'erba in uso non è toccato: le righe in più si aggiungono all'avvio, e un test avvisa se lo shader cambia forma.
- Ogni filo porta con sé la posizione del suo piede (UV di `GrassMeshes`), così si piega tutto insieme. Leggendo la griglia vertice per vertice le
  spighe al bordo della scia si strappavano. Costa pochi byte a vertice, una volta per tipo d'erba.
- La scia prende un po' d'ombra (`trodden_shade`): sul prato giallo, senza, non si legge.
- Fino a 16 corpi e 8 raffiche insieme. Chi salta non calpesta. Quando nulla si muove il calcolo si ferma.
- Memoria: meno di 1 MB. Tempo sulla scheda: da misurare sul PC.
- Confronto: `production/qa/evidence/tecniche-rendering/erba-che-sente-chi-passa.jpg`. Filmato e misura: `tools/godot/touch_field_film.tscn`. Spento nel gioco finché Valerio non lo vede.
- Collegamento a Wren, alle creature e ai colpi pesanti: `src/rendering/meadow_steps.gd`, si accende con `grass_feels_steps` su una terra.
- Passi dopo il sì: accenderlo e guardarlo in uno scontro vero; poi le impronte su neve e fango (voce B) con la stessa griglia.

## B. Impronte su neve e fango

La griglia dell'erba (16 cm a punto) è troppo grossa: a 4 cm le dita si impastano, a 1 cm servono 21 MB. Scelti 2 cm su 20,5 m, 5,2 MB.
Immagini: `production/qa/evidence/tecniche-rendering/impronte.jpg`.

**Aggancio proposto a chi cura il terreno**, in `src/levels/terrain_quality.gd`: includere `res://src/rendering/footprint_ground.gdshaderinc` in testa e
chiamare `footprints_on(v_vertex, v_camera_pos, VIEW_MATRIX, ALBEDO, NORMAL, roughness);` alla fine del `fragment()`. Provato su un piccolo Terrain3D con
lo shader del gioco. Letture in più per pixel: 0 fuori dalla finestra, 1 su suolo intatto, fino a 10 dentro un'impronta. Per timbrare sotto il piede vero
`foot_contacts.gd` dovrebbe dire quale osso ha toccato terra.

## C. Fumo illuminato da sei lati

`SixWaySmoke` può sostituire `ChimneySmoke` in `village_lights.gd` e `stillmere_levels.gd` con `SixWaySmoke.chimney(misura)`. Un foglio di 64 momenti,
2,8 MB. Consiglio: camini e fuochi sì, dopo che Valerio ha visto il confronto; polvere solo dopo aver tolto il bordo chiaro in controluce.
Immagini: `production/qa/evidence/tecniche-rendering/fumo-sei-luci.jpg`.

## Come misurarle sul PC

**Mappa dei costi**, per scegliere su cosa lavorare: `python tools/audit/gpu_cost_map.py --godot <eseguibile> --land hollow_plains
--views arrivo,borgo_alto,piazza_alto --out <cartella>`. Disegna ogni vista intera e poi senza una parte alla volta, e legge il tempo di ogni passata
dal profilo del motore. Vale per ogni terra che ha uno script `<terra>_shots.gd` con le viste.

Un solo comando, circa cinque minuti, scrive immagini, mappe e `report.json`:

```
godot --path . --resolution 2560x1440 res://tools/godot/rendering_ideas_probe.tscn -- <cartella>
```

Confronta a turno: com'è oggi, precisione adattiva a tre soglie, ombra del sole a 4 letture (voce 1), memoria del suolo (completa e leggera),
le due insieme, e una corsa in avanti di dieci secondi con e senza memoria del suolo (media, 95° percentile, picco). Scrive anche la memoria video occupata.

Con `borgo_alto,piazza_alto,arrivo,borgo 0.02 shadows` dopo la cartella misura solo l'ombra del sole a 16, 8 e 4 letture.

**Regola per decidere:** una tecnica entra solo se guadagna almeno 1 ms (il rumore fra due misure è circa 0,8 ms), la memoria video resta comoda nei 6 GB, non peggiora i picchi
durante la corsa e Valerio ha visto il confronto. Nel gioco oggi sono **spente**: nessuna scena le usa.

## Già provato e scartato, da non rifare

Occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m, letture di texture condivise (PR 583).
Il passaggio unico sul suolo uniforme (PR 619) ha dato 0–0,5 ms ed è già nel gioco.

## Licenze

Nessun codice altrui copiato. Godot e Terrain3D sono MIT; la memoria del suolo rielabora in esecuzione lo shader di Terrain3D già incluso nel progetto.
AMD FidelityFX Variable Shading è MIT. Da verificare prima di prenderne righe: Intel VALAR, ombre di contatto di Bend Studio.
Le fonti sono in `research_notes/Ottimizzazione Godot senza perdere qualità/FONTI.md`, sezione "Tecniche nuove".
