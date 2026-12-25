# Cedar Deep

Stato al 25/12/2026, ore 20 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Luce portata verso la tavola dei boscaioli: sole basso dietro il villaggio, raggi d'oro, lanterne accese anche di giorno, fondo blu (`cedar_deep_light_presets.json`). Costo in QHD da misurare.
- Cortecce nuove con rilievo vero su tutti i cedri, i ceppi, i tronchi caduti, le radici, l'acero e la felce arborea: otto cortecce diverse: [elenco](../../design/art/cortecce-per-terra.md). Fluidità sul PC da misurare.
- Suolo del bosco con dossi e sentieri, carbonai, resina, erbolaria, villaggio sulle funi, collezionabili (23 pezzi).
- Villaggio dei boscaioli ricomposto sulla tavola 02: sperone con la casa della campana, strada, ponti, parapetto, vedetta e primo piano da lavoro. Cedri della gola senza più radici sospese.
- Segheria, chiusa, torrente a pozze e cascata in lavorazione (PR 727).

## Decisioni e perché
- Il bosco usa fino a 65.536 nodi con valori propri, perché oltre il vecchio limite tronchi e ceppi uscivano rossi (E-50).

- Terreno e layout si rigenerano da `design/levels/cedar-deep/gen_*.py`: chi unisce per secondo una modifica al terreno rilancia i generatori, non risolve a mano `layout.json` e `height.r16`.
- Dopo ogni modifica al layout si lancia `scatter_note.py`, così il bosco già seminato non si rimescola.

## PR
- Unite: 528, 540, 694, 707, 714.
- Aperta: 727.

## Problemi aperti
- Piattaforme del Watch Ridge T1-T5 invisibili, inghiottite dal tronco.
- Cascata nella spaccatura della tavola 103: non fatta (la polla fra le radici è nella PR 727).
- Villaggio ricomposto: misura sul PC da fare (nel cloud, progetto ridotto: 1877 → 1886 MB, chiamate di disegno +2% nella vista della tavola).
- Misure sul PC non complete (erbolaria fino a 34k triangoli, cascata 31k).
- Manca la clip per la strada conosciuta a 9 m/s (vedi wren.md).

## Prossimo passo
Chiudere la PR 727 dopo le misure di pozza e polla.

## Dove leggere
- [livelli](../../design/levels/cedar-deep/)
- [incontri](../../design/mechanics/incontri-cedar-deep.md)
