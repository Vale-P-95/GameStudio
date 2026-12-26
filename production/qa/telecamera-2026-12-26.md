# Telecamera: Sentina nuova, sobbalzi di Scrivenhold, stanze di Cedar Deep

Seguito di `telecamera-2026-12-25.md`, con lo stesso giro automatico su `main` (bee21b71) prima e dopo le correzioni. Misure nel cloud, passo fisso a 60 fotogrammi al secondo.

| Dove | scatti gravi | scatti critici | dentro oggetti (s) | Wren nascosta (s) | dentro Wren (s) | sobbalzi |
|---|---|---|---|---|---|---|
| Sentina, giro intero | 8 → 7 | 2 → 1 | 24,0 → 9,7 | 18,1 → 11,8 | 0,5 → 0,5 | 1 → 0 |
| Scrivenhold, combattimento | 7 → 8 | 2 → 1 | 5,7 → 6,2 | 7,6 → 7,7 | 1,0 → 1,2 | 8 → 3 |

Le nove stanze di Cedar Deep, con la telecamera di prima: 82 scatti gravi e 2 critici in tutto, circa 9 per stanza, come nelle stanze delle altre terre. Pianure e Stillmere, controllate dopo la modifica nei punti di prova (giro, nemico, mira, riva): 2 e 0 scatti gravi, nessuno critico, nessun sobbalzo.

## Cause e correzioni

- **Argano, ingranaggi, archi e volte della Sentina.** Sporgono 35-50 cm dai muri e non hanno un corpo solido: la telecamera ci entrava. Ora 38 pezzi hanno i muri come disegnati, solo per la telecamera (`CameraWalls`), e tre grate piene di buchi sono una scatola sola. Dare un corpo solido anche a Wren è stato provato e scartato: gli scatti salivano a 23.
- **I 5 «tremolii» di Scrivenhold sul PC** erano sobbalzi laterali di 5-6 cm, visibili anche nel cloud. Quando un muro toglieva spazio sopra la spalla, la vista partiva di lato a velocità piena. Inoltre, quando la distanza si accorciava di colpo, il ritardo con cui la vista segue Wren si recuperava in un solo balzo. Ora tutti e due partono e si fermano dolcemente. Ne restano 3: due sul ponte del canale (-9, 3, 33), dove è Wren stessa a muoversi di scatto, e uno di 5 cm a (36, 2, 53).
- **Casa tonda a ovest di Cedar Deep.** Lo stendino appeso attorno alla stufa finiva davanti all'obiettivo: copriva Wren e mostrava l'interno vuoto del legno. In tutte le stanze ciò che sta a meno di 60 cm dall'obiettivo ora si dissolve; muri, soffitti e pavimento no.

## Restano

- Ferma con la schiena contro l'argano (37, 0, 6) e la vista rivolta alla sala, la telecamera può ancora stare dentro il pezzo.
- Il tarantasio copre Wren per 1,5 s vicino a (49, -2, 46).
- Il costo della dissolvenza sulla scheda video del PC non è misurato. Nessuna texture nuova: la memoria video non cambia.

## Immagini

In `production/qa/evidence/telecamera/`: `argano-chiuse-sentina.jpg` e `casa-tonda-cedar-deep.jpg` (prima a sinistra, dopo a destra), `casa-alta-cedar-deep.jpg` (dopo).
