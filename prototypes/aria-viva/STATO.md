# Aria viva: stato al 25/12/2026, 04:45 (ora italiana)

Prototipo, spento: nessun file del gioco è toccato. Provato solo con disegno software nel cloud, sulla valle di prova. **Nessun millisecondo misurato.**

## Che cosa c'è

- `aria/`: tutto unito in un effetto solo (foglio: `/mnt/project-files/tecniche-grafiche/aria-viva-prova-1.jpg`).
- `flusso/` nebbia fredda che scorre, `nubi/` nuvole e distanza, `vapore/` sbuffi e granelli, `frazione/` e `volume/` i due metodi in gara,
  `riferimento/` e `metro/` per giudicare, `controlli/` rapporti indipendenti, `terra/` ponte verso il gioco.

## Da decidere: con quale metodo fare la luce

| | Formula (`frazione/`, usata da `aria/`) | Celle (`volume/`) |
|---|---|---|
| Errore medio della luce | 0,5-0,6% | 4,5-10%, quasi tutto oltre 160 m |
| Letture in QHD | circa 83 milioni | circa 20 milioni |
| Stima sulla 1660 Super (incerta del doppio) | 3-5 ms il giudice, 2-3 ms l'autore di `aria/` | 0,8-1,3 ms |
| Fiamma davanti a uno sfondo lontano | perde metà della luce | giusta |

Il limite è circa 1 ms. Ipotesi da provare: celle entro 160 m, formula chiusa oltre, nebbia fredda dentro le celle o a parte.

## Prossimi passi, in ordine

1. Correggere gli errori di `controlli/matematica.md`: quota di riferimento di `flusso/heavy_air.gd` (nebbia alta 131 m dopo un salto di quota),
   Newton che non converge in giù e strati che spariscono dall'alto in `frazione/air_math.glslinc` (incluso da `aria/`), ombra dei brandelli, fase e guadagno unici.
   La storia che scivola è già corretta in `aria/`, non in `frazione/`.
2. Ridurre il costo (via i 7 giri di Newton per campione; provare il metodo misto) e portare `LocalAir.advance` fuori da GDScript (circa 1,1 ms di processore).
3. Raggi più forti: oggi 1,4-1,9 volte l'aria accanto, bersaglio 3-6.
4. `terra/attach.gd`: usare `aria/` al posto di `volume/`; percorsi `res://vapore/` che nel gioco non esistono; `fog_on = false` nelle stanze.
5. Vista vera: Cedar Deep `gola_guado` 12:30, Eight Vales `gola_ponte` 10:30 con `terra/scatta.sh`, prima e dopo.
6. Controllo indipendente di codice e resa, scheda in `docs/TECNICHE.md`, poi misura in QHD con Wren (thread "Eliminare scatti, pop-in e lampi").
   Prima di accenderla nel gioco: D-026 e D-053 escludono la volumetrica, serve la decisione di Valerio.

## Piano per il costo (deciso il 25/12 mattina, non iniziato)

- Togliere Newton: i punti di lettura si mettono con l'inversa chiusa di un solo strato e si pesano con la profondità ottica esatta fra i bordi. Non serve che i tratti siano uguali.
- Un terzo di risoluzione, con il punto scelto che cambia a ogni fotogramma e la storia che ricompone; meno passi (8) nell'aria di base.
- In gara con questa: celle entro 160 m più formula chiusa oltre (`ibrido/`).
- Compiti separati, uno per agente: `aria/` + `frazione/air_math`; `flusso/`; `vapore/` su scheda grafica; `terra/` con foto vere; `ibrido/`; poi due controllori.

## Il gioco importato nel cloud

**Da sistemare prima della prima foto:** in `banco` mancavano i file LFS di `assets/ui`, `audio` e due mappe di `src/levels/hollow_plains` (recupero avviato con `lfs_cache.py prendi`,
da ricontrollare, poi `--import`). `terra/scatti.gd:55` chiama `set_exit_code()`, che in Godot non esiste: lo script non parte.


`/home/user/banco`: copia con modelli e texture a 1024, importata (Cedar Deep, Eight Vales e Pianure; escluse con `.gdignore` Narrows, Floe, Scrivenhold,
Sentina, Stillmere e paesani). Se manca si rifà con i passi "Riduci le texture" e "Import del progetto" di `.github/workflows/godot-ci.yml`: oltre un'ora.
Agenti: usare il tipo generico, quelli specialisti si fermano a 20 turni.
