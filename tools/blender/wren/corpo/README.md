# Corpo di Wren: dal modello Tripo al personaggio con scheletro

Gli script numerati si lanciano in ordine dalla radice del repository e si scambiano i file nella cartella di lavoro `/tmp/wren-corpo/`. La testa finita sta in `/tmp/wren-testa/` ([script](../testa/README.md)). Servono Blender 5.3 come modulo Python (`bpy`) e `scipy`; 04, 08, 11, 14 e 15 chiedono anche `opencv`.

| Passi | Cosa fanno |
|---|---|
| 01-04 | raddrizzano e riducono il modello Tripo, danno un nome a ogni zona e portano le quattro viste approvate sulla sua sagoma |
| 05-09 | separano giacca, farsetto, braghe, stivali e bracciale, stendono un solo atlante 4K e lo riempiono con le viste |
| 10-15 | la mano destra dalle sue quattro viste; la sinistra è lo specchio con segni e tono diversi |
| 16 | mette testa, collo, capelli e mani sul corpo, con i polsi dentro bracciale e polsini |
| 17 | giunture lette sulle tavole; 17a e 17b fanno borsa e pendenti dalla tavola 7 |
| 18 | 98 ossa, con quelle di giacca, borsa e pendenti, e pesi |
| 19 | chiude la mano sul manico della spada; `prova_presa.py` la mostra e la misura |

`colletto.py` costruisce colletto, camicia e lacci per il passo 05, sulle misure prese da `collo_misure.py` a testa montata.

`pose.py` rende le pose estreme, `video.py RESTO MODULO` i fotogrammi del filmato di prova, `creta.py` un controllo rapido, `luce_tavola.py` le rese con la luce morbida delle tavole. `cuoci_ao.py` ed `esporta_testa.py` preparano il volto per la prova dei materiali in `prototypes/volto-materiali/`.

I file pesanti stanno nei file del progetto, `wren/corpo/lavoro/`.
**Da sapere:** i percorsi sono stati unificati dopo, e la catena intera non è ancora stata rilanciata da zero in questa forma.
