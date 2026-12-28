# Luce che attraversa i materiali: guida di lettura

> Che cosa di questa ricerca è nel gioco, in prova o scartato: schede [luce](../../tecniche/luce.md) e [indice delle tecniche](../../TECNICHE.md).

Ricerca del 25/12/2026 per foglie, neve, ghiaccio, pelle, cera, stoffe, pelo, piume e colore rimbalzato. Prototipi: `prototypes/luce-nei-materiali/`.

| File | Che cosa contiene |
|---|---|
| [fonti-foglie-pelo-stoffa.md](fonti-foglie-pelo-stoffa.md) | 34 fonti: ottica delle foglie, luce nelle chiome, capelli e pelo, piume, tessuti |
| [fonti-neve-ghiaccio-pelle-rimbalzo.md](fonti-neve-ghiaccio-pelle-rimbalzo.md) | 45 fonti: ottica di neve e ghiaccio, diffusione nella pelle, spessore, rimbalzo di colore |

**Da dove vengono.** Articoli scientifici (SIGGRAPH, EGSR, The Cryosphere), misure di laboratorio, presentazioni di studi di videogiochi (GDC, SIGGRAPH Advances) e il codice sorgente di Godot 4.7.2.
Ogni voce dice se è stata letta davvero, letta in estratto o solo trovata. Nessun codice è stato copiato. Alcuni titoli e anni vanno ricontrollati prima di citarli: sono elencati nei file.

**Da leggere per primi**
1. Jacquemoud e Baret, PROSPECT, e la teoria di Kubelka e Munk: di che colore esce la luce da una foglia o da una stoffa.
2. Habel e altri 2007: foglie in tempo reale.
3. Picard 2016 e Libois 2013: perché neve e ghiaccio diventano blu con lo spessore.
4. Christensen e Burley 2015, Penner 2011: luce nella pelle.
5. Wronski 2014 (Assassin's Creed 4): luce rimbalzata letta da una mappa dall'alto.

**Cose utili scoperte nel sorgente di Godot 4.7.2**
- Uno shader con la propria `light()` spegne `BACKLIGHT` e la trasparenza alla luce del motore.
- `light()` viene chiamata anche dove l'ombra è piena: una luce che attraversa si può calcolare lì.
- La profondità della mappa delle ombre non è leggibile da shader o compute: lo spessore va precalcolato.
- `LIGHT_VERTEX` sposta il punto in cui si legge l'ombra, ma anche nebbia, direzione dello sguardo e lampade.
