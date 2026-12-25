# Rilievo vero delle superfici (prototipi, spenti nel gioco)

Obiettivo: terra, roccia, corteccia, muri e tetti con profondità, contorno e ombre propri, a partire dalle mappe di altezza,
al posto di superfici piatte con una normal map. Ricerche: `docs/ricerche/rilievo-superfici/`.

| Cartella | Che cosa prova | Esito |
|---|---|---|
| `suolo/` | anello di geometria fitta attorno a Wren (passo da 1,6 cm) + marcia corta nel pixel sul dettaglio che la mesh non porta | **vince** sulla tessellazione di Terrain3D |
| `gioco/suolo/` | lo stesso anello sul terreno vero delle Pianure, con i suoi colori e la sua luce | **sì** su piazze, strade e greto; nullo sui pendii |
| `scolpito/` | muri, tetti e tronchi scolpiti dalla mappa di altezza, con triangoli solo dove servono | **sì** per i pezzi nuovi (gronde, spigoli, tetti) |
| `pixel/` | rilievo e contorno nel pixel shader, senza cambiare la mesh | sì sulle mesh semplici |
| `gioco/edifici/` | lo stesso sugli edifici veri delle Pianure | solo paglia e legno da vicino; pietra **no** |
| `rocce/` | muri, fontana e massi esistenti ritagliati pietra per pietra, con UV ricotte e nessuna texture nuova | **sì** su mura e muretti sotto i 3 m; massi non ancora |
| `luce/` | ombre proprie e cavità da orizzonti precalcolati a 8 direzioni | base comune degli altri |
| `ibrido/` | altezze ricavate per gli atlanti degli edifici esistenti | usate da `gioco/edifici` |

**Il suolo è passato in `src/rendering/ground_relief.gd`, riscritto e ancora spento**: scheda in `docs/TECNICHE.md`. Qui resta la prima versione.

Le tavole prima e dopo sono in `tavole/`. **Nessun millisecondo è misurato sulla GTX 1660 Super**: tutto è stato disegnato
dal processore. La stima del revisore per il suolo così com'è è 3-5 ms in QHD: troppo, va alleggerito prima di accenderlo.

## Difetti noti, trovati da chi non aveva scritto il codice (`revisioni/`)

- `pixel/relief_surface.gdshaderinc`: `ALPHA_ANTIALIASING_EDGE` manda i pezzi fra i trasparenti; per il gioco serve `discard`.
- `pixel/relief_march.gdshaderinc`: il tronco usa una formula approssimata, sbaglia fino a 2 cm di quota a vista radente.
- `suolo/README.md`: il riferimento "da 3,9 mm" è così fitto solo entro 1 m; gli errori in tabella valgono come ordine di grandezza.
- `scolpito/`: 4/8/16/32 mm sono tolleranze tipiche, non errori massimi garantiti; la mesh d'ombra sporge fino a 5 cm in rari punti.
- Resa: fughe troppo scure e pietre troppo gonfie nelle scene di prova; ritocchi con valori in `revisioni/revisione-resa.md`.

## Uso

    python3 comune/prepara_materiali.py <cartella della libreria> [nomi]
    python3 comune/orizzonte.py [nomi]
    ./esegui.sh res://<cartella>/<scena>.tscn -- <argomenti>     # README di ogni cartella

`gioco/banco_gioco.tscn` tiene aperte le Pianure ed esegue in coda gli script di prova, così il gioco si avvia una volta sola.
`materiali/`, `uscita/` e `addons/` (link a `../../addons`) non stanno in git. Molte altezze della libreria erano capovolte
(profondità al posto di altezza): gli script lo controllano confrontandole con la normal map.
