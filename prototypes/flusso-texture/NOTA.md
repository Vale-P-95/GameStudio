# Stato al 25/12/2026, 11:25 (pausa per i consumi)

**Fatto.** Cinque prototipi con README e tavola, studio delle fonti, studio del codice di Godot, due controlli indipendenti con difetti corretti, confronto con Godot 4.8. Tutto nel cloud: nessun millisecondo è misurato sulla GTX 1660 Super.

| Pezzo | Esito |
|---|---|
| `livelli/` + `bisogno/` | Funziona senza toccare gli shader: corridoio da 672 MB a 251 di picco, immagine uguale quando i livelli arrivano in tempo. È la strada da portare su una terra vera. |
| `pagine/` | Un 16K in 101 MB invece di 725 a QHD. Tre letture per punto invece di due. Con la regola corretta in corsa a QHD resta morbido il 10% dei punti: la previsione va migliorata. |
| `compressione/` | 13% in meno di BC7 senza cambiare shader (447 MB contro 513 su 28 mappe). |
| `oltre-4k/` | Tessuto e muratura migliorano molto; la corteccia va giudicata da Valerio (sembra sughero più che cedro). |
| `godot-48/` | Restare alla 4.7.2: lo streaming della 4.8 non anticipa e lascia più fotogrammi morbidi. |

**Prossimo passo: Cedar Deep vera, con Wren e le armi.** Il ramo contiene il main del 25/12 mattina (PR 726 e 735 comprese).
1. `terra-vera/` è scritta ma **mai eseguita**: `run.sh list|shots|walk cedar_deep <cartella> [viste] [MB]`. `shots` fotografa lo stesso fotogramma fermo con il flusso e a piena risoluzione, con la memoria di entrambi; `walk` cammina a 5 m/s con disco simulato a 500 MB/s.
2. Nel contenitore (se esiste ancora) c'è un'importazione vecchia in `.godot`, da aggiornare con `--import`. Prima: `python3 tools/pipelines/lfs_cache.py prendi 'assets/art/3d/**' 'assets/art/environments/**' 'assets/art/creatures/leshy/**' 'assets/art/textures/**' 'assets/ui/**'` e `git lfs checkout 'assets/**'`. Ci sono `.gdignore` temporanei nelle altre terre, esclusi da git.
3. Comprimere tutto richiede ore: usare `run.sh list` per sapere quali texture usa Cedar Deep con Wren, e segnare BC7 solo quelle con `pack_textures.gd -- --write <percorsi>`.
4. Per un primo piano con più dettaglio: una texture 8K fatta con `oltre-4k/` e tenuta dal flusso dei livelli, senza cambiare shader.
5. Controllo indipendente della resa, scheda in `docs/TECNICHE.md`, PR, risultato a Valerio con una sola tavola.
6. Solo per la versione finale: misura in QHD chiesta alla sessione "Eliminare scatti, pop-in e lampi".

Le modifiche ai file `.import` fatte dall'importazione non vanno in git.
