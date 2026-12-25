# Stato al 25/12/2026, 05:15 (pausa per i consumi)

**Fatto.** Cinque prototipi con README e tavola, studio delle fonti, studio del codice di Godot, due controlli indipendenti con difetti corretti, confronto con Godot 4.8. Tutto nel cloud: nessun millisecondo è misurato sulla GTX 1660 Super.

| Pezzo | Esito |
|---|---|
| `livelli/` + `bisogno/` | Funziona senza toccare gli shader: corridoio da 672 MB a 251 di picco, immagine uguale quando i livelli arrivano in tempo. È la strada da portare su una terra vera. |
| `pagine/` | Un 16K in 101 MB invece di 725 a QHD. Tre letture per punto invece di due. Con la regola corretta in corsa a QHD resta morbido il 10% dei punti: la previsione va migliorata. |
| `compressione/` | 13% in meno di BC7 senza cambiare shader (447 MB contro 513 su 28 mappe). |
| `oltre-4k/` | Tessuto e muratura migliorano molto; la corteccia va giudicata da Valerio (sembra sughero più che cedro). |
| `godot-48/` | Restare alla 4.7.2: lo streaming della 4.8 non anticipa e lascia più fotogrammi morbidi. |

**Prossimo passo: Cedar Deep vera, con Wren e le armi.**
1. Nel contenitore l'importazione del progetto è finita (`.godot`, 6,5 GB). Ci sono `.gdignore` temporanei (esclusi da git) in alcune terre e i `.import` modificati: non vanno in git (`git checkout -- assets` alla fine).
2. Segnare BC7 le texture usate da Cedar Deep, Wren e armi con `tools/godot/memory_lens/pack_textures.gd -- --write <percorso>` e reimportare.
3. Scrivere `terra-vera/`: carica Cedar Deep con il giocatore in tre modi (com'è oggi, BC7, flusso dei livelli), stesse viste, foto e memoria texture. Uso di `TextureStreamer` + `SceneNeed`: nei README dei due pezzi; `always_full` per `assets/art/environments/terrain/*`.
4. Controllo indipendente della resa, scheda in `docs/TECNICHE.md`, PR, risultato a Valerio con una sola tavola.
5. Solo per la versione finale: misura in QHD chiesta alla sessione "Eliminare scatti, pop-in e lampi".
