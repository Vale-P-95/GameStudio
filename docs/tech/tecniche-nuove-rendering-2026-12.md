# Tecniche nuove per grafica e fluidità, dicembre 2026

Cosa fanno gli altri motori e i giochi pubblicati che Godot non fa, che cosa ci conviene scrivere da soli e in che ordine.
Riferimento: Pianure in QHD sulla GTX 1660 Super, borgo dall'alto 23,5 ms, obiettivo 16,7 ms, senza perdere nulla nell'immagine.

I numeri sono di tre tipi: **misurato da noi** sul PC, **pubblicato** da altri sul loro hardware, **stimato** da me partendo dai primi due.
Finché una voce non è misurata sul PC, il guadagno è una stima.

## Classifica

| # | Tecnica | Da dove viene | Guadagno in QHD | Effetto sull'immagine | Rischio | Lavoro | Stato |
|---|---|---|---|---|---|---|---|
| 1 | **Memoria del suolo già dipinto** | Unreal (Runtime Virtual Texture), Battlefield 3, Far Cry 4 | stimato 2–5 ms dall'alto, meno di 1 ms a piedi nell'erba | uguale a occhio: differenza media 0,8 su 255, nitidezza 99–100% | medio: circa 680 MB di memoria video | fatto il prototipo | da misurare sul PC |
| 2 | **Ombra del sole con meno letture dove non serve** | GPU Gems 2, cap. 17 | stimato circa 1 ms | identica fuori dai bordi | medio: serve un Godot compilato da noi | 2–3 sessioni | la sonda ne misura già il tetto massimo |
| 3 | **Ombre lontane aggiornate a turno** | Unity HDRP, Cyberpunk 2077, Insomniac | stimato 0,7–1 ms | piccoli scatti nelle ombre lontane che si muovono | medio-alto: Godot compilato da noi | 3–4 sessioni | rimandata |
| 4 | **Erba scelta dalla scheda grafica** | Ghost of Tsushima | da stimare dopo la misura per parti in QHD | uguale, o più erba a parità di costo | medio | 3 sessioni | rimandata |
| 5 | **Precisione di calcolo adattiva** (VRS guidato dal contenuto) | Gears 5, Unreal, NVIDIA Adaptive Shading | stimato 0,3–1 ms (altrove 8–14%, da noi molto meno: vedi sotto) | differenze sotto la soglia dell'occhio, regolabile | basso: si spegne con un interruttore | fatto il prototipo | la sonda lo misura insieme al resto |
| 6 | **Ombre di contatto nello spazio schermo** | Bend Studio (Days Gone) | costa, non guadagna (stimato 0,3–0,6 ms) | **migliora**: fili d'erba, sassi e zampe toccano terra | basso | 1–2 sessioni | da fare quando c'è margine |
| 7 | **Risoluzione dinamica** | Unreal, Unity | quanto serve | perde nitidezza nei momenti pesanti | medio: in Godot ogni cambio dà uno scatto | 2 sessioni | sconsigliata, solo rete di sicurezza |

Le voci 1 e 5 si sommano solo in parte: agiscono entrambe sul costo per pixel del terreno.

## 1. Memoria del suolo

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

## Come misurarle sul PC

Un solo comando, circa cinque minuti, scrive immagini, mappe e `report.json`:

```
godot --path . --resolution 2560x1440 res://tools/godot/rendering_ideas_probe.tscn -- <cartella>
```

Confronta a turno: com'è oggi, precisione adattiva a tre soglie, ombra del sole a 4 letture (il tetto della voce 2), memoria del suolo (completa e leggera),
le due insieme, e una corsa in avanti di dieci secondi con e senza memoria del suolo (media, 95° percentile, picco). Scrive anche la memoria video occupata.

**Regola per decidere:** una tecnica entra solo se guadagna almeno 1 ms (il rumore fra due misure è circa 0,8 ms), la memoria video resta comoda nei 6 GB, non peggiora i picchi
durante la corsa e Valerio ha visto il confronto. Nel gioco oggi sono **spente**: nessuna scena le usa.

## Già provato e scartato, da non rifare

Occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m, letture di texture condivise (PR 583).
Il passaggio unico sul suolo uniforme (PR 619) ha dato 0–0,5 ms ed è già nel gioco.

## Licenze

Nessun codice altrui copiato. Godot e Terrain3D sono MIT; la memoria del suolo rielabora in esecuzione lo shader di Terrain3D già incluso nel progetto.
AMD FidelityFX Variable Shading è MIT. Da verificare prima di prenderne righe: Intel VALAR, ombre di contatto di Bend Studio.
Le fonti sono in `research_notes/Ottimizzazione Godot senza perdere qualità/FONTI.md`, sezione "Tecniche nuove".
