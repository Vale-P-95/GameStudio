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
| 20 | toglie la fodera della giacca dove non si vede mai (13.141 triangoli): bucava il cuoio sotto l'ascella |
| 21 | ascelle della giacca: il nero lasciato dal modello di partenza diventa cuoio |
| 22 | fianco delle braghe: la chiazza liscia dove la tavola aveva la mano riceve la saia |
| 23 | altezza: scala uniforme a 1,80 m di maglie, espressioni e ossa. Il fattore resta nell'armatura (`scala_corpo`) |
| 24 | versioni per la distanza, `_l1` e `_l2`, sullo stesso scheletro |
| 25 | tacco e suola degli scarponi seguono solo il piede |
| 26 | quattro ossa per il movimento dei capelli, pesi solo verso le punte |
| 27 | chiude i fianchi della maglia sotto la giacca e toglie il bordo nero all'orlo |
| 28 | l'interno grigio del bavero, che sembrava strappato, diventa cuoio (corregge `W_colore`) |
| 29 | le ciocche più basse delle tempie nascono a punta |
| 30 | toglie schiena e spalle del farsetto e la fodera sopra le spalle, sempre coperte dalla giacca: col braccio avanti bucavano il cuoio. Va dopo 27 e 24 |
| tavola_scheletro, tavola_scheletro_componi | tavola delle ossa ricavata dal modello, con la distanza di ogni giuntura dalla superficie |

`colletto.py` costruisce colletto, camicia e lacci per il passo 05, sulle misure prese da `collo_misure.py` a testa montata.

`pose.py` rende le pose estreme, `video.py RESTO MODULO` i fotogrammi del filmato di prova, `creta.py` un controllo rapido, `luce_tavola.py` le rese con la luce morbida delle tavole. `cuoci_ao.py` ed `esporta_testa.py` preparano il volto per la prova dei materiali in `prototypes/volto-materiali/`.

I file pesanti stanno nei file del progetto, `wren/corpo/lavoro/`.
**Da sapere:** i percorsi sono stati unificati dopo, e la catena intera non è ancora stata rilanciata da zero in questa forma.
