# Colpi di spada a due mani: come si muove il corpo

> Che cosa di questa ricerca è in prova o scartato: scheda [animazioni](../../tecniche/animazioni.md).

Ricerca del 29/12/2026 per il colpo pesante di Wren, dopo il parere di Valerio sul primo ("va rifatto").

## Come leggere questa cartella
- **Fonti:** siti di scherma storica europea (scuole e studiosi di spada a due mani tedesca) e il riassunto di una tesi di biomeccanica. Sono spiegazioni di insegnanti, non misure.
- **Letto davvero:** solo i testi, con un riassunto automatico della pagina. **Non** ho guardato i video né i fotogrammi, e della tesi ho letto solo il riassunto.
- **Dedotto:** tempi, angoli e pose di Wren sono scelte nostre, verificate sullo scheletro e a occhio.

## Che cosa dicono le fonti
| Punto | Che cosa se ne ricava | Fonte |
|---|---|---|
| Partenza | Guardia alta sulla spalla destra, piede sinistro e spalla sinistra avanti, peso ben piantato sulla gamba dietro | [longsword.academy](https://longsword.academy/en/longsword/zornhaw-ort/), [myArmoury](https://myarmoury.com/feature_arms_gls.html) |
| Da dove viene la forza | Dalla gamba dietro e dai fianchi; braccia e spalle restano morbide. All'impatto il fianco destro è spinto avanti | [handout di taglio, Selohaar](https://www.selohaar.org/CW2010/CW_Cutting_Class_Handout.pdf), longsword.academy |
| Ordine | Busto e fianchi si muovono separati, non in blocco. La spalla sinistra guida all'inizio, la destra alla fine | longsword.academy |
| Passo | Colpo da destra, passo col piede destro. Tre tempi possibili: prima il colpo (veloce e debole), insieme, prima il passo (lento e più potente) | Selohaar |
| Impatto | Braccia distese in modo uguale ma non bloccate, mani sulla mezzeria, filo allineato al taglio | Selohaar, myArmoury |
| Fine | La lama finisce bassa dal lato opposto a quello di partenza, con la guardia che si ricompone | myArmoury |
| Errori comuni | Tirare di braccia o di spalle, non fare il passo, mani fuori dalla mezzeria, punta che scende prima del colpo | Selohaar |
| Velocità | La punta della spada tocca circa 14 m/s nel colpo più rapido misurato | [tesi, Università di Bielefeld](https://pub.uni-bielefeld.de/record/2937422) |

## Perché il primo colpo pesante non funzionava
- **Fonte sbagliata:** era una battuta di baseball (CMU 124_07). Mani e lama erano state guidate a mano sopra un corpo che faceva un altro gesto: da qui la mancanza di coordinazione.
- **Fianchi e peso:** il bacino restava alto e il busto finiva dritto, a braccia incrociate in alto: nessuna caduta di peso dietro la lama.
- **Impatto:** la spazzata passava all'altezza del collo, su un piano orizzontale, con le braccia raccolte.
- **Polsi:** non c'era un limite alla piega. Nelle prime prove delle pose nuove la mano sinistra arrivava a 80-138°: una mano che stringe un manico si ferma molto prima.

## Che cosa facciamo
Fendente diagonale dalla spalla destra al fianco sinistro, con passo del piede destro. Pose costruite da zero, senza cattura
(`tools/blender/wren/anima/chiavi.py`, scheda `schede/pesante_pose.json`): guardia, carica, passo, impatto, seguito, ritorno.

## Cercato senza un buon risultato
- Tavole di Joachim Meyer (1570) su Wikimedia Commons: il servizio ha rifiutato le richieste per troppo traffico.
- Catture di spada a due mani con licenza usabile: vedi la scheda [salti, capriole e colpi](../../tecniche/animazioni.md#salti-capriole-e-colpi-da-movimento-catturato).
- Video: da guardare con il browser dell'app sul PC, se il ritmo dell'animazione non convince.
