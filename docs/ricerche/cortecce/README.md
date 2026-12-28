# Cortecce: fonti e prove

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [piante](../../tecniche/piante.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026. Domanda: come avere cortecce con rilievo vero, pulite, nello stile del gioco e facili da variare.

| Fonte | Tipo | Che cosa ne abbiamo preso | Licenza |
|---|---|---|---|
| [Poly Haven, texture di corteccia](https://polyhaven.com/textures/bark) | scansioni di tronchi veri | solo l'altezza, come grana finissima; i nomi usati sono in `tools/art/bark/barks.json` | [CC0](https://polyhaven.com/license) |
| [Material Maker](https://github.com/RodZill4/material-maker) | programma a nodi | corteccia di conifera della libreria: esaminata e scartata | MIT |
| Tavola Muse Image 2.0 (`assets/art/concept/environments/cortecce-tavola-riferimento.jpg`) | immagine generata, 0,25 crediti | guida per colori e forme, mai usata come texture | vedi `AI_ASSET_LOG.md` |

## Metodi messi a confronto

| Metodo | Esito |
|---|---|
| Material Maker (corteccia dei cedri già nel gioco) | piatta e stirata sulle radici; giudicata su ciò che c'era, senza un nuovo render |
| Immagine generata usata come texture | bella, ma con luce dipinta, senza altezza vera e con le giunte visibili |
| Scansione usata così com'è | vera, ma rumorosa e fuori stile; alcune hanno bande che si ripetono |
| **Forme costruite in metri + grana della scansione + rilievo inciso nel tronco** | scelto: pulito, si ripete senza giunte, ogni specie è una ricetta |
