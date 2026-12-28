# Difetti grafici tipici e come si tolgono

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [luce](../../tecniche/luce.md), [fluidita](../../tecniche/fluidita.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026, chiesta da Valerio. **Niente installato, provato o misurato.** "Da noi" viene da [ERRORI.md](../../ERRORI.md), [pop-in.md](../../tech/pop-in.md) e da una ricerca nel codice.

## I tre buchi più importanti

1. **Bande nel cielo e nelle sfumature**: `use_debanding` non risulta acceso nel progetto. Si accende con un'impostazione, la guida di Godot la dà per molto economica. Da guardare in un cielo al tramonto prima e dopo.
2. **Nessun controllo automatico per sfarfallio e tremolio** (bordi sottili, ombre che strisciano, z-fighting): oggi li scopriamo solo se li vede Valerio.
3. **Nessun controllo di oggetti sospesi o compenetrati** nei livelli: E-135, E-138, E-141 sono tutti di questo tipo.

## Tabella

| Difetto | Come si riconosce | Rimedio in Godot | Da noi | Controllo per il collaudatore |
|---|---|---|---|---|
| Cose che compaiono di colpo, cambi di dettaglio | Camminando qualcosa appare o scatta | Intervalli di visibilità con margine; dissolvenza; per le mesh importate la soglia LOD | **Presente**: `DrawDistance` (+15% e rientro nel piede), pop-in.md, E-62/70/71/73 | **Presente**: `popin_walk` |
| Livelli doppi o con buco al cambio | Due versioni insieme, o nessuna, di lato allo schermo | La distanza si misura al centro del riquadro: usare `visibility_parent` o riquadri uguali | Regola `LodBounds.share` in pop-in.md | Cercare intervalli sovrapposti o bucati |
| Ombra sbagliata o mancante durante la dissolvenza | Sfera con ombra di cubo (video di Wilmink) | La dissolvenza a puntini va esclusa dal passaggio ombre; senza `visibility_range` i livelli restano tutti disegnati | La nostra stringe nel vertice (`far_fade`), non ha questo caso; i materiali normali usano i puntini | Coppie con dissolvenza senza intervallo |
| Texture che arrivano tardi | Superfici sfocate che poi si definiscono | Caricare in anticipo su un filo separato, schermata di caricamento | Non risulta un nostro caso; memoria ridotta con BC7 (E-134) | Scatto a confronto subito e dopo 2 s |
| Scatto alla prima comparsa di un effetto | Un fermo solo la prima volta | Ubershader di Godot 4.4+; creare una volta la scena in anticipo; accendere presto le funzioni (MSAA, sonde, vettori di moto) | **Presente**: `pipeline_warmup.gd`, E-72 | **Presente**: `popin_walk` conta le compilazioni; estenderlo al combattimento, soprattutto `SURFACE` e `DRAW` |
| Bordi che sfarfallano in lontananza | Puntini e scalette che brulicano con la camera | MSAA (solo bordi), alpha-to-coverage per foglie ed erba, TAA o FSR 2, rugosità limitata per i riflessi | MSAA 2x di base | Camminata fissa, differenza tra fotogrammi successivi in lontananza |
| Z-fighting | Due superfici che si alternano muovendosi | Distanziarle; alzare `near` della camera, abbassare `far` | Nessun controllo | Cercare facce quasi coincidenti (`blender-asset-qa`) |
| Ombre a righe (acne) o staccate (peter-panning) | Strisce sulle facce illuminate, o ombra che non tocca il piede | `shadow_bias` e `shadow_normal_bias` (meglio il secondo), 4 fasce, distanza massima più corta | Bias 1,6 e 4 fasce senza fusione in `day_night_cycle` | Primo piano dei piedi a tre ore del giorno |
| Ombre che tremano o con cuciture tra le fasce | Bordi che strisciano mentre il sole gira | `blend_splits` (costa), sfocatura stabile, sole a scatti piccoli | Ipotesi già in salto-grafico-godot-4.7, non provata | Camera ferma, differenza tra fotogrammi |
| Scie (ghosting) | Alone dietro chi si muove | Solo con TAA o FSR 2: vettori di moto, maschera per le trasparenze | TAA spento; E-103 era la scia disegnata, non questo | Solo se si accende FSR 2 |
| Strappo dell'immagine | Linea orizzontale spostata girando | V-Sync | C'è l'opzione nel menu | Nessuno |
| Vestiti, capelli e telecamera che attraversano | Pelle che buca, camera nel muro | Pesi, spinta verso l'esterno, collisioni dei capelli; braccio della camera | Camera **presente** (`CameraArm` prevede i muri); vestiti aperti in E-97/98/129 | Spazzata di pose estreme con conta delle compenetrazioni |
| Piedi che scivolano | Il piede a terra si muove | Piedi piantati, velocità legata alla clip | `foot_planter`, `creature_footing`, E-104/150 | **Presente**: `creature_motion_audit` |
| Oggetti sospesi o affondati | Ombra staccata, base visibile | Appoggiare al terreno con un raggio alla posa | E-135/138/141; test solo per le armi trovate | Raggio verso il basso per ogni oggetto, segnalare oltre 5 cm |
| Giunte e ripetizione delle texture | Cuciture, disegno che si ripete | UV senza spigoli, texture ripetibili, variazione per posizione | E-61, E-123, shader di pietra e terreno | Vista dall'alto, ricerca di ripetizioni a occhio |
| Bande di colore | Cielo a fasce | `use_debanding`; rumore nelle texture | **Manca** | Sfumatura del cielo ingrandita |
| Bordi delle trasparenze e ordine sbagliato | Aloni, oggetti davanti a quelli che stanno dietro | Ritaglio con alpha-to-coverage; `render_priority`, `sorting_offset` | E-35, E-38 | Guardare foglie, nebbia e acqua da due lati |
| Luce che trapela | Chiarore negli interni o sotto i muri | Muri con spessore, lanciatori d'ombra chiusi, ombra a due facce | Non risultano voci | Interni con il sole basso |
| Buchi nella geometria | Si vede il cielo o il vuoto | Chiudere la maglia; controllare facce girate | E-28, E-125, E-140 | Camminata con sfondo di colore acceso e conta di quel colore |

## Tre prove

| # | Prova | Dove | Guadagno atteso | Come si misura |
|---|---|---|---|---|
| 1 | Accendere `use_debanding` | tutto il gioco | Cielo senza fasce, costo quasi nullo | Stesso tramonto prima e dopo, millisecondi |
| 2 | Controllo degli oggetti sospesi o affondati | una terra | Trova il tipo di errore di E-135/138 | Numero di segnalazioni vere su quelle totali |
| 3 | Sfondo di colore acceso per trovare i buchi | interni e borghi | Buchi trovati prima di Valerio | Conta dei punti di quel colore |

## Fonti: che cosa ho letto davvero

Lette (le parti sul tema):
- Godot 4.7: [limiti del 3D](https://docs.godotengine.org/en/4.7/tutorials/3d/3d_rendering_limitations.html) (bande, z-fighting, trasparenze), [scatti da compilazione](https://docs.godotengine.org/en/4.7/tutorials/performance/pipeline_compilations.html),
  [anti-aliasing](https://docs.godotengine.org/en/4.7/tutorials/3d/3d_antialiasing.html), [ombre](https://docs.godotengine.org/en/4.7/tutorials/3d/lights_and_shadows.html), [intervalli di visibilità](https://docs.godotengine.org/en/4.7/tutorials/3d/visibility_ranges.html)
- Video [LODs demystified](https://www.youtube.com/watch?v=etvs8CynGqg) (trascrizione intera e un fotogramma)
- Video [anti-aliasing e upscaling in Godot](https://www.youtube.com/watch?v=a38KDd1NhTo) (trascrizione e due fotogrammi)

Texture in ritardo, strappo dell'immagine, luce che trapela e compenetrazioni: per questi i rimedi vengono da pratica comune e dal nostro registro, non da una fonte letta in questo giro.
