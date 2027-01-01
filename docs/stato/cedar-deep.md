# Cedar Deep

> **Archiviata il 30/12/2026 (D-099).** Descrive la fase iniziale superata: non fa testo e non si aggiorna. Per il gioco attuale parti dall'[indice](README.md).

Stato al 27/12/2026, ore 17 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Tre luoghi nuovi dalle tavole (27/12):** la portineria con gli stendardi al ponte di cedro (tavola 117), la casa del lume su un ceppo gigante, unita da un ponte di funi al villaggio sulle funi (116), la conca della sorgente con cascata, pozza, tettoia e grotta di radici (115). Portineria, torre e grotta si visitano dentro. Dati in `outposts/luoghi.json` (`gen_places.py`), terreno e acqua in `gen_hollow.py`: [scheda](../../design/levels/cedar-deep/cedar-deep-level-design.md#36-facoltativi). Il cedro accanto alla portineria è arretrato di 2,5 m perché le radici non entrino nella stanza; il resto del bosco non si è spostato (`scatter_base` in `luoghi.json`). `verify_cedar_deep` entra a piedi nelle tre stanze. Confronto: `production/qa/evidence/environments/cedar-deep-luoghi-nuovi-2026-12-27.jpg`. Memoria video nel progetto ridotto in cloud: da 677 a 726 MB (solo geometria, nessuna texture nuova). Costo sul PC da misurare.
- **Nascondiglio acceso (27/12):** la dispensa nel cedro cavo si apre e dà il maglio marchiatore dei tagliaboschi ([armi](../../design/mechanics/armi-oggetti-valuta.md#15-dove-si-trovano-le-armi-delle-terre)).
- **Scale e ingressi (27/12):** la piattaforma sul cedro regge e si apre sul ponte di corda; le scale di corda del villaggio sulle funi arrivano all'anello alto (prima lo superavano di sei metri) e si salgono; lanterna dei boscaioli spostata dalla porta ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Rupe del villaggio e gola (27/12):** pietra grigio viola scura a fenditure verticali, come nelle tavole 01 e 02, al posto di quella crema; le ombre larghe seguono le crepe e non la sfocano più (`shade_break` in `gorge_rock.gdshader`). Anche i moduli di rupe della valle vestono la stessa roccia: circa 11 MB in meno. Prima e dopo: `production/qa/evidence/environments/pendii-e-rupi-2026-12-27.jpg`. Costo sul PC da misurare.
- **Collaudo a piedi (26/12, sera):** nessun difetto critico. Corretti: il sentiero dei cacciatori passava dentro un cedro di fondo, il tronco del riparo stava sul sentiero per il Watch Ridge, le due scale di corda dei nuclei non comparivano (`forest_rope_ladder` senza voce in catalogo; ora sono accorciate con `sy`).
- **Superfici con volume (26/12):** intonaco di argilla e pietra di campo; pareti e massi con fratture, terra rossa e fango nuovi. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Bosco attorno al villaggio (26/12):** 21 cedri di fondo da est a ovest passando per sud (`BOSCO_GIRO`): il cielo aperto tra i tronchi non si vede più dalla strada, dal cortile, dalla terrazza e sotto i cedri. Sottobosco lontano blu-viola invece che verde-azzurro. Memoria uguale. Prima e dopo: `production/qa/evidence/environments/cedar-deep-villaggio-bosco-intorno-2026-12-26.jpg`.
- **Villaggio dei boscaioli, quarto giro (26/12):** 17 pezzi rifatti sulla tavola 02: tetti ad assi larghe con cuscini di muschio, case tonde dorate su mensole curve, casa alta con balconi, tronchi con gli anelli, scivolo, gru e cavalletto. Strada di fango con solchi e pozze, rupe grigia a blocchi, 11 tronchi e il sottobosco che chiudono il fondo. Ogni dettaglio c'è a tutte le distanze: in 13 pezzi il modello leggero nasce da quello ricco (`RELOD` in `build.py`). Vista della tavola nel cloud: primitive da 4,78 a 4,27 milioni, memoria da 1.996 a 1.985 MB. Prima e dopo: `production/qa/evidence/environments/cedar-deep-villaggio-quarto-giro-2026-12-26.jpg`. Misura sul PC da fare.
- **Vita negli ambienti (26/12):** sei corvi, polline nei raggi, api alle arnie, amuleti e lanterne che dondolano; animali ridotti da 147 a 59 e al massimo 14 svegli insieme (erano 31). Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- Cielo e sfondo lontano (26/12): le pareti della valle coperte di cedri giganti, fila su fila nella foschia. Si regola in `tools/art/sky/ranges/cedar_deep.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- **Pioggia tolta per ora (27/12, D-070):** via la pioggia e la luce spenta che portava. Il grigio piatto era la nebbia dell'anello del leshy, che tocca la stessa strada: ora si chiude solo negli ultimi 6 m prima del bordo invece di 14 (`MIST_DEPTH`). La pioggia arrivava con la scena della Strada della Tempesta e con un riposo su sei, e lì l'orologio si fermava. Per rimetterla basta togliere `off` da `cedar_storm` in `cedar_deep_light_presets.json`. Resta da decidere il testo della scena `a2_storm`, che parla ancora di pioggia.
- **Raggi dal sole visibile (27/12):** i raggi dipinti seguono il sole a ogni ora (`src/levels/atmosphere/light_shafts.gd`); prima avevano un'inclinazione fissa di 58°. Prima e dopo: `production/qa/evidence/environments/cedar-deep-raggi-dal-sole-2026-12-27.jpg`.
- **Aria con volume (27/12, D-069): nel gioco ma spenta.** La prima misura in QHD costava 2,3 ms e non è passata; alleggerita, aspetta la seconda. Raggi da dietro tronchi e case, foschia e nebbia bassa calcolati da noi, al posto dei raggi e dei fogli di nebbia dipinti. Si accende con `"on": true` in `src/rendering/living_air/data/cedar_deep.json`.
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Luce portata verso la tavola dei boscaioli, rivista il 26/12: sole basso dietro il villaggio, raggi d'oro, lanterne accese anche di giorno, fondo blu-grigio appena viola invece che verde acqua, primo piano più caldo (`cedar_deep_light_presets.json`). Costo in QHD da misurare.
- Cortecce nuove con rilievo vero su tutti i cedri, i ceppi, i tronchi caduti, le radici, l'acero e la felce arborea: otto cortecce diverse: [elenco](../../design/art/cortecce-per-terra.md). Fluidità sul PC da misurare.
- Suolo del bosco con dossi e sentieri, carbonai, resina, erbolaria, villaggio sulle funi, collezionabili (23 pezzi).
- Villaggio dei boscaioli ricomposto sulla tavola 02: sperone con la casa della campana, strada, ponti, parapetto, vedetta e primo piano da lavoro. Cedri della gola senza più radici sospese. Secondo giro sulle masse: casa alta quasi 18 m sullo sperone, due cedri più grandi con case tonde e scale a chiocciola attorno al tronco, cielo chiuso da 11 cedri lontani, cavalletto grande con la sega. Terzo giro: case tonde a 16,5 m, più vicine e dentro l'inquadratura della tavola.
- Scala della casa alta (26/12): sbuca in un vano aperto con la sega lunga a riposo, al posto del finto buco nero nel soffitto. Controllo: `tools/godot/stairs_check.gd`.
- Acqua (tavole 36 e 103): chiusa e canale che muovono la segheria, torrente a pozze e salti, cascata di 3,6 m, polla ai piedi di un cedro vivo, con radici della sua stessa corteccia (`bark_of_cedar.py`) e il suo ruscello. Misurata sul PC in QHD: pozza 18,74 ms, polla 18,53, cascata 19,62, tutte più svelte di prima.
- Chiome e foglie più piene e dettagliate da vicino: dieci cedri, acero d'ombra, mirtillo, pigne e felce gigante ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (cedri, acero d'ombra): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12, PR 840):** torrente e cascata limpidi, senza aghi sulla superficie, salti come lamina sottile.

## Decisioni e perché
- Il bosco usa fino a 65.536 nodi con valori propri, perché oltre il vecchio limite tronchi e ceppi uscivano rossi (E-50).

- Terreno e layout si rigenerano da `design/levels/cedar-deep/gen_*.py`: chi unisce per secondo una modifica al terreno rilancia i generatori, non risolve a mano `layout.json` e `height.r16`.
- Dopo ogni modifica al layout si lancia `scatter_note.py`, così il bosco già seminato non si rimescola.

## PR
- Unite: 528, 540, 694, 707, 714, 727, 786, 793, 795, 799, 802, 828.

## Problemi aperti
- Piattaforme del Watch Ridge T1-T5 invisibili, inghiottite dal tronco.
- Cascata nella spaccatura della tavola 103: non fatta: davanti alla parete della gola sembrava un oggetto posato.
- In QHD le viste sul torrente stanno a 18,5-19,6 ms, sopra i 16,7. Main era più svelto fino a `ef28447f` (pozza 16,87): il rincaro è in verifica nel lavoro sulle prestazioni. Le ombre leggere di massi e radici (PR 804) non spostano i ms. Il villaggio sta a 23,4-25,5 ms: pesano gli oggetti (6,8 ms, 2,6 milioni di triangoli), la decorazione (4,4) e l'ombra del sole (4,3). La mappa del 27/12 dice che il limite sono i punti da colorare: con metà pixel per lato si scende a 15,5 ms nel villaggio e a 9,9 al torrente. In prova sul PC le [foglie disegnate come solide](../TECNICHE.md#foglie-disegnate-come-solide) e i [bordi e colori separati](../TECNICHE.md#bordi-pieni-colori-su-un-quarto-dei-punti).
- Tavole non ancora in gioco: 105 (passerelle), 113 (tenda e ringhiera del piazzale), 110 (torcia, braciere, lampade a fungo), 102 (muschio a barba, fiori bianchi), 101 (cedro con contrafforte di assi).
- Villaggio ricomposto: misura sul PC da fare (nel cloud, progetto ridotto: primo giro 1877 → 1886 MB; secondo giro 1998 → 2004 MB, chiamate di disegno 3259 → 3206 e triangoli 2,89 → 3,66 milioni nella vista della tavola).
- Colori del villaggio: i cedri lontani escono viola per la foschia blu-viola, i tronchi vicini troppo arancio per luce e tinte. Segnalato a chi cura luce e cortecce, con le prove.
- Misure sul PC non complete (erbolaria fino a 34k triangoli, cascata 31k).
- Manca la clip per la strada conosciuta a 9 m/s (vedi wren.md).

## In pausa: Cedar Deep sotto 16,7 ms in QHD (27/12)
Le misure sul PC sono ferme finché Valerio non le riapre. Mappa dei costi sul commit `5e8d660d`, millisecondi risparmiati togliendo ogni voce (si coprono, non si sommano):

| Voce | Villaggio (25,53 ms) | Torrente, pozza (18,51 ms) |
|---|---|---|
| Metà pixel per lato | 10,08 | 8,59 |
| Metà pixel per lato, bordi 4x | 8,74 | 7,75 |
| Bordi e colori separati | 6,30 | 5,61 |
| Nodo `Objects` (case, cedri, lampade, fuochi) | 6,80 | non riportato |
| Decorazione | 4,42 | 1,56 |
| Ombra del sole | 4,34 | 3,25 |
| Luci | 2,86 | non riportato |
| Terreno | 1,85 | 5,35 |
| Erba | 1,49 | 0,95 |
| Bagliore | 1,44 | 1,90 |
| Passata dei solidi / dei trasparenti / di profondità | 11,48 / 4,67 / 3,90 | 11,06 / 2,29 / 2,12 |

Rumore: 0,29 ms nel villaggio, 2,42 alla pozza (lì sotto quel valore non si legge). Alla ripresa:
1. Rilanciare `gpu_cost_map.py --land cedar_deep --views villaggio,torrente_pozza --pictures` in QHD.
2. **Foglie disegnate come solide**: se il guadagno c'è, la modifica a `storybook_leaves` e `crown_leaves` la fa chi cura le piante, dopo la PR 871. Prima guardare bordi 2x e MSAA spento, foglie di taglio e punte sottili da lontano in movimento, ombre di contatto e nebbia sulle chiome.
3. **Bordi e colori separati**: torrente a circa 12,9 ms, villaggio a 19,2, ma immagine più morbida. Valerio giudica le immagini prima di accenderla; da provare con Wren e creature in movimento.
4. Resta da cercare il rincaro della pozza fra `ef28447f` (16,87 ms) e `634bc204` (19,76).

## Prossimo passo
Riportare le viste sul torrente sotto 16,7 ms in QHD, poi scegliere quali tavole mancanti costruire.

## Dove leggere
- [livelli](../../design/levels/cedar-deep/)
- [incontri](../../design/mechanics/incontri-cedar-deep.md)
