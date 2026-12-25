# Rilievo nel pixel sugli edifici delle Pianure (PROTOTYPE - NOT FOR PRODUCTION)

**Ipotesi:** gli edifici veri guadagnano volume dal solo pixel shader, senza cambiare i modelli.
**Stato:** concluso sull'immagine; **tempo su GPU non misurato** (qui c'è solo Vulkan software).
**Esito:** sì per paglia e legno da vicino; quasi nulla per pietra e intonaco. Tavola: `../../tavole/gioco-edifici.jpg`.

## File
- `kit_surface_relief.gdshader`: shader del kit più il rilievo (parti segnate RELIEF). `kit_relief.gdshaderinc`: strisce dell'atlante e ombra.
- `pannello.gd`: veste i 1278 materiali del kit e li rimette com'erano. `viste.gd`: lavoro per il banco condiviso.

## Come funziona
- **Metri per pixel** dalle derivate di posizione e UV. Un pezzo rimpicciolito ha rilievo più basso; uno stirato non supera la profondità nominale.
- **Marcia** dentro il riquadro della striscia, da 4 a 20 passi. Colore, normale, ORM e grana si leggono nel punto trovato, con le derivate originali e `stone_shift`.
- **Orizzonti** in 8 direzioni, corretti per lo stiramento: ombra propria (`min` con la shadow map) e occlusione dentro ALBEDO, tolta dalla luce diretta.
- **`LIGHT_VERTEX`** sul raggio di sole che arriva al punto; il sole viene dal globale `sun_glint`, che esiste già.
- **Spegnimento:** marcia tra 4 e 2 pixel di sporgenza, luce tra 2 e 0,7 pixel di profondità. In ombra piena si salta il conto della luce, non la marcia: `fragment()` non conosce l'ombra.
- **Profondità** (`relief_gains`): legno 1,5 (3,3 cm), pietra 1 (4,5 cm), paglia e zolla 0,9 (7 cm), resto 1. Con paglia a 1,2 i mazzi sembrano radici.

## Uso
    p.start(host); p.wear(true); p.set_all({"relief_gain": 1.0}); ...; p.stop()   # stop() è obbligatorio

## Misure (1280x720; differenze su 255, solo pixel del kit)
| Vista | Kit / schermo | Pixel in marcia | Letture altezza: per pixel in marcia / del kit | Fondo oggi-oggi | Rilievo spento | Rilievo |
|---|---|---|---|---|---|---|
| paglia 3 m | 56% | 89% | 5,1 / 4,5 | 0,46 | 0,70 | 17,9 |
| trave 2 m | 94% | 52% | 5,7 / 3,0 | 0,96 | 1,07 | 6,6 |
| piazza | 72% | 38% | 4,9 / 1,9 | 0,77 | 0,92 | 6,6 |
| borgo_scala | 48% | 0% | 0 | 4,94 | 5,14 | 6,3 |
| pietra 2-3 m | 71% | 0% | 0 | 8,84 | 8,94 | 8,5 |
| edificio_vicino | 84% | 65% | 2,5 / 1,6 | 0,47 | 0,57 | 1,9 |

- "Rilievo spento" sta a 0,1-0,25 dal fondo (foglie, nuvole e gente si muovono tra uno scatto e l'altro): la `light()` vale quella del motore.
- Le letture sono stimate da soglie. Vanno aggiunte 2 letture di orizzonti dove la luce è accesa.
- **Memoria:** 5,5 MB per atlante (altezza 2048 BC4, orizzonti 1024 BC3), 11 MB per i due; non compresse 32 MB. Compresse cambiano 1,7 su 255 di media.
- **Movimento** (paglia, passi di 2 cm): cambia oltre 32/255 il 14,3% dei pixel, oggi il 10,3%. Un po' più vivo; da guardare nel gioco.

## Limiti
- **Sagoma lasciata fuori.** Nel campione (22 GLB) solo il 12-15% di legno e pietra ha normali lisce; il 76% degli spigoli di pietra è a normali spezzate, quindi un guscio si aprirebbe.
  Il ritaglio per curvatura funziona, ma scopre il guscio del contorno a inchiostro: banda arancione (`sagoma_scartata.jpg`).
- **Pietra:** ogni pietra è fatta di facce piane; la marcia spezza le crepe a ogni spigolo (`pietra_crepa_spezzata.jpg`: oggi, x1, x2). Qui è spenta (`relief_stone_march`), resta solo l'ombra.
  Per i muri serve la geometria: spigoli smussati e superficie scolpita (`../../scolpito`, provato lì su un altro muro, non su questi pezzi).
- Intonaco: marcia quasi inutile (0,6 cm), costa in `edificio_vicino`. Da spegnere sotto 1 cm.
- Il bordo di gronde e travi resta dritto. Non provati: lampade di notte, bagnato e brina con rilievo acceso, altri atlanti.

## Passi per la versione in `src/`
1. Misurare sulla 1660 Super in QHD: spento, solo orizzonti, completo. 2. Spegnere la marcia su intonaco, cotto e ferro.
3. Importare le tre mappe per atlante (niente sRGB, niente "fix alpha border") e assegnarle in `KitSurface._dress`; dove mancano, `relief_gain` 0.
4. Riscrivere include e shader secondo gli standard, con interruttore nella qualità grafica. 5. Per i muri, prova di pietre scolpite su un solo pezzo.
