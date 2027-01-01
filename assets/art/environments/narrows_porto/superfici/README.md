# Superfici nuove del porto: indice

Generato da `tools/blender/narrows_porto/superfici/materiali.py`: non modificarlo a mano.

**Come si usano:** il nome della superficie in Blender è il nome del materiale, le UV sono metri divisi per il lato (`LATI` in `pezzi_veri.py`), la vena del
legno corre lungo V, la gomena lungo U. Il colore dei vertici tinge il pezzo; l'alfa dei vertici a 0 lo bagna. I parametri (vernice, licheni, muschio, marea...)
si cambiano in un nuovo `.tres`, senza immagini nuove.

![Tutti i materiali](../../../../../production/qa/evidence/narrows-porto/materiali-nuovi-indice-2027-01-01.jpg)

| Materiale | Per che cosa | Lato (m) | Immagini | MB |
| --- | --- | --- | --- | --- |
| `intonaco_rosa` | locanda: muri all'aperto | 2 | muro_rosa, 2048 | 10.7 |
| `intonaco_rosa_riparo` | locanda: sotto la gronda e la pergola | 2 | muro_rosa, 2048 | 0 (già contate) |
| `intonaco_rosa_rovinato` | locanda: spigoli, zoccolo, lato mare | 2 | muro_rosa, 2048 | 0 (già contate) |
| `ardesia_licheni` | tetti di locanda e veleria | 1.5 | ardesia_vecchia, 2048 | 10.7 |
| `trave_vecchia` | travi, pali, macchine pesanti | 1.2 | trave_vecchia, 2048 | 10.7 |
| `quercia_carico` | montacarichi: travi che portano | 1.2 | trave_vecchia, 2048 | 0 (già contate) |
| `trave_al_sole` | pergola, albero di carico, timpani | 1.2 | trave_vecchia, 2048 | 0 (già contate) |
| `corteccia_vite` | tronco e tralci della pergola | 0.5 | corteccia_vite, 1024 | 2.7 |
| `assi_mare` | veleria: pareti e imposte | 1 | assi_mare, 2048 | 10.7 |
| `assi_mare_umide` | veleria: piede delle pareti, lato nord | 1 | assi_mare, 2048 | 0 (già contate) |
| `tela_cerata` | veleria: vela stesa e teli | 1.2 | tela_cerata, 2048 | 10.7 |
| `tela_cerata_bagnata` | teli sotto la pioggia o sul relitto | 1.2 | tela_cerata, 2048 | 0 (già contate) |
| `tela_ocra` | veleria: la vela tinta di fresco, stesa al sole | 1.2 | tela_cerata, 2048 | 0 (già contate) |
| `granito` | basamenti di veleria e locanda | 1.5 | granito, 2048 | 10.7 |
| `blocchi_pilone` | ponte di corda: piloni | 1.5 | blocchi_pilone, 2048 | 10.7 |
| `blocchi_al_sole` | ponte di corda: piloni sulla cima, asciutti e chiari | 1.5 | blocchi_pilone, 2048 | 0 (già contate) |
| `assi_calpestate` | ponte: assi dove si passa | 1 | assi_calpestate, 2048 | 10.7 |
| `canapa_grossa` | ponte: gomene portanti e corrimano | 0.16 | canapa_grossa, 1024 | 2.7 |
| `fasciame_nero`, `cinta_nera` | nave nera: fasciame e cinte di pece | 1 e 1.2 | assi_mare e trave_vecchia, 2048 | 0 (già contate) |
| `fasciame_consumato` | nave nera: fianchi della cabina, pece mangiata dal sole | 1 | assi_mare, 2048 | 0 (già contate) |
| `legno_scolpito` | nave nera: cornici e stemma | 0.8 | come `legno_nave` | 0 (già contate) |
| `albero_nave` | nave nera: albero, bompresso, pennone, aste | 1 | come `legno_nave` | 0 (già contate) |
| `vela_ocra` | nave nera: vela strappata | 1.2 | tela_cerata | 0 (già contate) |
| `vetro_nave` | nave nera: finestre e lanterna | - | nessuna | 0 |
| `colatura` | ruggine e sale sotto i ferri, colore dai vertici | - | colatura_ca, 512 | 0.3 |
| `stiva_calce` | nave nera: fodera della stiva passata a calce | 1 | assi_mare, 2048 | 0 (già contate) |
| `pannello_avorio` | nave nera: pannelli alti della cabina | 1 | assi_mare, 2048 | 0 (già contate) |
| `rovere_cabina` | nave nera: telai e mobili della cabina | 1 | assi_calpestate, 2048 | 0 (già contate) |
| `macina`, `mattone` | nave nera: macine; focolare | 1.5 | granito, 2048 | 0 (già contate) |
| `vimini_nassa` | nave nera: nasse e ceste | 0.16 | canapa_grossa | 0 (già contate) |
| `ghiaia_zavorra`, `cenere` | nave nera: zavorra; focolare | 1.6 e 1.5 | `narrows_riva`: ghiaia e sabbia | 0 (già contate) |
| `carta_nave` | nave nera: carta nautica sul tavolo (disegnata da `carta_nave.py`) | - | carta_nave, 1024 x 592 | 0.8 |
| `fasciame_rosso` | relitto: scafo dipinto di rosso | 1 | assi_mare, 2048 | 0 (già contate) |
| `fasciame_ocra` | relitto: fascia ocra | 1 | assi_mare, 2048 | 0 (già contate) |
| `fasciame_nudo` | relitto: legno senza vernice, con marea | 1 | assi_mare, 2048 | 0 (già contate) |
| `legno_marcio` | relitto: interno, chiglia, coste rotte | 0.8 | legno_marcio, 2048 | 10.7 |
| `fasciame_pece` | relitto: opera viva, pece sbiadita | 1 | assi_mare, 2048 | 0 (già contate) |
| `stiva_legno` | relitto: assi e pagliolo visti da dentro | 1 | assi_mare, 2048 | 0 (già contate) |
| `trave_relitto` | relitto: coste, bagli e traverse al riparo | 1 | assi_mare, 2048 | 0 (già contate) |
| `ferro_nave` | relitto: cardini, fasce e chiodi mangiati dal sale | 0.5 | ferro_forgiato, 1024 | 2.7 |
| `legno_nave` | relitto: murate, puntelli, dritti e telai al sole | 1 | assi_mare, 2048 | 0 (già contate) |
| `cabina_rossa` | relitto: pareti della cabina | 1 | assi_mare, 2048 | 0 (già contate) |
| `cabina_ocra` | relitto: fasce della cabina | 1 | assi_mare, 2048 | 0 (già contate) |
| `ferro_forgiato` | staffe, fasce, catene, chiodi | 0.5 | ferro_forgiato, 1024 | 0 (già contate) |
| `ferro_carico` | montacarichi: catene, ganci, fasce lucidate dall'uso | 0.5 | ferro_forgiato, 1024 | 0 (già contate) |
| `ferro_arrugginito` | chiodi e ferri del relitto | 0.5 | ferro_rugginoso, 1024 | 2.7 |
| `larice_marea` | pontile della spiaggia: assi e travi | 1 | assi_mare, 2048 | 0 (già contate) |
| `larice_palo` | pontile della spiaggia: pali, con il piede bagnato | 1 | assi_mare, 2048 | 0 (già contate) |
| `quercia_catrame` | cancello dello scivolo | 1 | assi_calpestate, 2048 | 0 (già contate) |
| `ferro_cancello` | bandelle, chiodi e ganci del cancello: ferro consumato, si stacca dal legno scuro | 0.5 | ferro_forgiato, 1024 | 0 (già contate) |
| `scafo_miele` | panca con vista | 1 | assi_calpestate, 2048 | 0 (già contate) |
| `scafo_seduta` | panca con vista: dove ci si siede; assi cambiate del pontile | 1 | assi_calpestate, 2048 | 0 (già contate) |
| `roccia_viva` | scogli e rupe della secca | 1.8 | roccia_viva, 2048 | 10.7 |
| `muschio_fitto` | pietra coperta, gocciolatoi, lato nord | 1.5 | granito, 2048 | 0 (già contate) |
| `fango` | secca e piede dei pali | 1.5 | fango, 1024 | 2.7 |
| `bronzo_verde` | pulegge, serratura, campana | 0.5 | ferro_forgiato, 1024 | 0 (già contate) |
| `piombo` | toppe dello scafo | 0.5 | ferro_forgiato, 1024 | 0 (già contate) |

Denti di cane (strato sopra pietra e legno, sotto la marea): 2.7 MB. Comuni a tutti (tre trame, licheni e muschio, scaglie): 14.7 MB.

**Totale con tutto in memoria: 137 MB per 36 materiali** (BC7 con mipmap, calcolato). Un materiale del porto di prima ne pesa circa 48.
