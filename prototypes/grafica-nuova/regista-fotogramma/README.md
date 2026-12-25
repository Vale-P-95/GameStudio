<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Regista del fotogramma

Stato: concluso come prova (dicembre 2026). Ipotesi: un coordinatore che esegue a piccoli passi i
lavori pesanti, entro il tempo che resta nel fotogramma, toglie gli scatti senza far comparire
buchi. **Confermata nel prototipo per gli scatti; non dimostrata l'utilita' dell'anticipo.**

## Problema
Godot non ha un bilancio di tempo per il lavoro sul thread principale: istanziare scene, riempire
MultiMesh, creare collisioni e materiali, liberare nodi avvengono quando il codice li chiama.

## Come funziona
- `regista/frame_job.gd`: un lavoro e' una sequenza di passi (`add_pure`, `add_main`) con
  priorita' e scadenza (`Callable` che dice fra quanti secondi serve).
- `regista/cost_model.gd`: per ogni tipo di passo impara media e 90 esimo percentile.
- `regista/frame_director.gd`: ordina per urgenza, manda i passi puri su `WorkerThreadPool`,
  esegue i principali finche' la coda alta sta nel bilancio
  (`16,7 - margine - gia' speso - disegno CPU`, fra 0,5 e 6 ms). Chi e' in ritardo puo' arrivare
  a 8 ms; un passo troppo grosso parte dopo 20 fotogrammi; `oversized_kinds()` lo segnala.
- `seconds_until()`: stima dalla velocita' del giocatore fra quanto una cella servira'.

Parametri esportati nel regista e nel banco. `drain()` esegue tutto subito (schermate di attesa).

## Come si rifa' la prova
    ./esegui.sh test                 # 32 controlli, exit diverso da 0 se falliscono
    ./esegui.sh misure cavalcata     # anche: affanno, limite (circa 8 minuti a scenario)
    ./esegui.sh viste cavalcata      # lavapipe, molto lento (circa 0,5 s per fotogramma)
    ./esegui.sh tavola               # confronto.jpg

Le `misure/` in cartella sono quelle della tavola. `viste` intero supera i 10 minuti: la corsa del
regista e' stata fatta con `--ultimo=360`.

## Correzioni dopo la revisione indipendente
- Con un limite di fotogrammi (`Engine.max_fps`) l'attesa del limitatore contava come tempo speso
  e il bilancio scendeva a 0,5-1,3 ms. Corretto: il fotogramma comincia al primo passo di fisica o
  di processo dopo il disegno. A 30 fps il bilancio ora è 6 ms (cloud, gioco vuoto). Le misure qui
  sotto sono headless, senza limitatore, e non sono state rifatte.
- Un lavoro senza passi ora chiama `on_done`.
- Nello scenario `limite` mancano le misure di `regista senza worker`: lo "zero mancanti" non vale
  per quel modo in quello scenario.

## Banco di prova
Percorso a zigzag, celle di 16 m chieste a 64 m e necessarie a 44 m. Per cella: terreno (4 strisce
di dati, mesh, materiale), collisione, 1600 ciuffi d'erba in 4 blocchi, 10 oggetti con collisione,
in una cella su quattro una "creatura" di 30 parti, poi lo scarico a passi.

Modi: `subito` (tutto quando la cella e' chiesta); `fisso` (2 celle intere per fotogramma, la
seconda solo sotto 3 ms, come `GrassRing`, ma con celle molto piu' pesanti delle sue); `regista
senza worker`; `regista senza anticipo` (scadenza dalla sola distanza); `regista`.

## Misure (mediana di 3 giri, ms, headless nel cloud, 4 core condivisi, carico medio 1-7)
Il resto del gioco e' **simulato** con un'attesa attiva. Valgono i rapporti, non i millisecondi.

| scenario | modo | media | p95 | p99 | picco | fotogrammi > 16,7 |
|---|---|---|---|---|---|---|
| cavalcata 16 m/s | subito | 11,2 | 26,3 | 34,2 | 47,6 | 191 |
| | fisso | 11,1 | 25,2 | 28,0 | 30,2 | 229 |
| | regista senza worker | 11,1 | 15,4 | 15,6 | 16,5 | 0 |
| | regista | 9,9 | 12,6 | 14,3 | 17,7 | 2 |
| affanno 32 m/s | fisso | 15,8 | 29,4 | 30,9 | 33,6 | 460 |
| | regista senza worker | 20,1 | 25,6 | 29,1 | 35,1 | 1594 |
| | regista | 13,4 | 15,6 | 16,1 | 20,7 | 2 |
| limite 48 m/s | fisso | 15,9 | 29,2 | 31,0 | 33,4 | 465 |
| | regista | 13,6 | 15,8 | 16,5 | 21,8 | 10 |

- **Oggetti mancanti**: zero in tutti i modi e scenari, tranne `regista senza worker` in affanno
  (mediana 2 oggetti-fotogramma, peggiore 9 su 1800 fotogrammi).
- **Anticipo**: nessuna differenza misurabile da `senza anticipo`. La capacita' di lavoro supera
  di molto la domanda, quindi l'ordine conta poco.
- **Worker**: decisivi quando il tempo e' poco. Senza, il regista e' peggiore di `fisso` in media
  e in fotogrammi oltre 16,7 ms (in affanno).
- **Resa**: a fotogrammi 330, 345, 360 `fisso` e `regista` sono identici (0 pixel diversi, stesse
  draw call 193-223 e primitive circa 565-626 mila). Non e' una prova di pop-in: in questo scenario
  nessuno dei due ne ha.
- **Perdite**: il test di carico/scarico ha trovato un ciclo di riferimenti (cella -> lavoro ->
  `Callable` -> cella, 9 oggetti a ciclo: 1623 -> 1659). Corretto con `FrameJob.release()`:
  1608 -> 1608 dal secondo al sesto ciclo.
- **Passi grossi**: con il terreno in un passo solo (11-13 ms) il regista sforava (p99 dei lavori
  circa 15 ms senza worker). Spezzato in 4: circa 6 ms.

## Limiti
- E' cooperativo: non accorcia un passo. Ogni lavoro va spezzato a mano.
- Headless non paga l'invio alla GPU di mesh e MultiMesh ne' la compilazione delle pipeline:
  questi scatti non sono misurati. Il prototipo non li risolve.
- La sottrazione del tempo di disegno CPU (`measure_render_tail`) e' spenta nel banco; il test
  verifica solo che la configurazione di fabbrica giri. Da tarare sul PC.
- Un tipo di passo deve avere costo simile ogni volta, o la stima serve a poco.
- I passi puri non devono toccare l'albero; la sicurezza fra thread dei dati letti va verificata
  caso per caso.
- Mai provato sulla GTX 1660 ne' nel gioco.

## Dove agganciarlo nel gioco (nessun file modificato)
Oggi in `src/` l'unico lavoro a flusso durante il gioco e' l'erba; il resto si costruisce al
caricamento del livello. Quindi il guadagno in partita e' subito disponibile solo al punto 1.

1. **Erba**: `src/levels/dressing/grass_ring.gd`, `_process` (righe 125-142) e `_fill` (253-294).
   Il bilancio `FRAME_BUDGET_USEC` (riga 19) lascia il posto al regista; `_fill` si divide in
   calcolo del `MultiMesh.buffer` e assegnazione. `_height_source` e `_allowed` leggono Terrain3D:
   **la lettura da un worker non e' verificata**; finche' non lo e', passi principali a blocchi.
2. **Celle di arredo e collisioni**: `src/levels/dressing/land_dressing.gd`, `_add_cell` (406),
   `_add_hulls` (511), `_add_trunks` (767), `_add_outline` (812). Vantaggio sul caricamento; per
   averlo in partita servirebbe introdurre lo streaming (scelta di architettura).
3. **Creature**: `src/levels/cedar_deep/cedar_deep_world.gd`, `_build_cedar_creatures` (660), e
   `src/levels/stillmere/stillmere_world.gd`, `_build_placeholders` (795). Utile se nasceranno per
   prossimita'; il caricamento della risorsa andrebbe su `ResourceLoader.load_threaded_request`
   (non usato nel prototipo).

L'ingresso in `src/` richiede l'approvazione di technical-director e una riscrittura secondo gli
standard di produzione.

## Fonti e skill
Tecnica nota: schedulazione a bilancio con scadenze ("time slicing", earliest deadline first).
Riferimento di memoria, non consultato ora: Unreal ha un bilancio per lo streaming dei livelli.
Skill lette e applicate: `performance-optimization` (bilancio, misura, p95/p99, tre giri),
`godot-gdscript-headless-testing` (runner SceneTree con exit code). API usate
(`WorkerThreadPool`, `RenderingServer.frame_post_draw`) eseguite su 4.7.2.
