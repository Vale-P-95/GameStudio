# Tecniche degli studi per alleggerire il porto

Ricerca del 28/12/2026, chiesta da Valerio. Traguardo: 60 fps stabili a 2560 × 1440 su GTX 1660 Super senza perdita visibile (D-086).
**Niente di quanto segue è stato provato o misurato.** Una tecnica entra nelle [schede](../../tecniche/fluidita.md) solo con il suo responso misurato.
Non ripete la [ricerca del 25/12](README.md) né ciò che è già in gioco o scartato ([indice](../../TECNICHE.md#scartate)).

## Che cosa abbiamo visto nel porto

Lettura del codice del ramo `claude/project-thread-d940m1` al commit `ae13671c` (PR 889), senza modificarlo e senza avviarlo.

| Osservazione | Dove |
|---|---|
| Al tramonto ci sono **due luci direzionali con ombra**: il sole e il cielo aperto (`OpenSky`, 60 m). La seconda ridisegna le ombre della scena una volta in più | `open_sky.gd`, `narrows_porto.tscn` |
| Di giorno il filtro delle ombre del sole è al massimo (`SOFT_ULTRA`), al tramonto `SOFT_HIGH` | `narrows_porto.gd`, `_filter_shadows` |
| La luce del focolare **si sposta a ogni fotogramma**, quindi la sua ombra si ridisegna sempre: 2 facce nelle stanze, 6 nella locanda | `room_fire.gd`, riga 115 |
| Le lanterne accese hanno ombra, con dissolvenza oltre i 25 m | `finished_corner.gd` |
| Ombre del sole fino a 130 m in un luogo di circa 85 × 80 m | `narrows_porto.gd`, `shadow_distance` |
| Nessuna occlusione: dentro una stanza nulla spegne esplicitamente il porto fuori | nessun `Occluder` nel porto |

Sono ipotesi su dove cercare, non colpe accertate: decide la misura voce per voce sul PC.
Le misure note: casa 46-56 fps e rimessa 42-55 in QHD, punto peggiore 23 ms, frena la scheda video.

## Candidate, dalla più promettente

L'ordine è un giudizio, da rifare con i numeri del giro sul PC.

| # | Tecnica | Chi la usa | Da noi | Rischio per l'immagine | Si può verificare nel cloud |
|---|---|---|---|---|---|
| 1 | **Ombre ferme tenute in memoria**: si ridisegna solo ciò che si muove | Cyberpunk 2077 (strati statico e mobile per le luci locali); Insomniac (scorrimento delle cascate) | Focolare: ombra aggiornata più di rado, o luce che sfarfalla solo d'intensità. Sole e cielo: Godot 4.7 non ha la memoria per il Forward+ | Nullo per il sole; sul focolare le ombre danzano meno: va guardato | Solo il confronto delle immagini |
| 2 | **Meno lavoro per la seconda luce**: meno oggetti che fanno ombra al cielo aperto, o la sua ombra cotta una volta nei modelli fermi | Cottura della luce indiretta: God of War, The Last of Us Part II | `shadow_caster_mask` di `OpenSky` su grandi volumi soltanto | Basso con le sagome grandi (l'ombra è larghissima); cotta, da confrontare | Sì: disegni e triangoli, differenza fra immagini |
| 3 | **Ombre di sagome semplificate** e niente ombra ai pezzi piccoli | Cyberpunk 2077, pratica comune | Già fatto in parte (`SHADOWS_ONLY`): estenderlo a tutto il porto | Nullo se la sagoma coincide | Sì |
| 4 | **Ombre solo fin dove si vede**: distanza e divisioni delle cascate sulla misura del luogo | Cyberpunk 2077 (cascate scelte per intervallo) | Provare 90-100 m invece di 130 | Nullo o migliore da vicino; controllare il promontorio | Sì |
| 5 | **Scelta di che cosa disegnare dentro le stanze** (portali): fuori si disegna solo ciò che porte e finestre lasciano vedere | Pratica comune negli interni | A mano per stanza: spegnere le zone che nessuna apertura mostra | Nullo se l'elenco è giusto; da provare a ogni finestra | Sì: disegni e immagini |
| 6 | **Visibilità calcolata prima**, per zona e per ora del giorno | Cyberpunk 2077 (ombre, ogni 2 ore, "milioni di triangoli" in meno) | Già annotata come idea nostra (R-022) | Nullo se l'elenco è giusto | Sì |
| 7 | **Unione degli oggetti uguali** (casse, lanterne, reti, barili) in un solo disegno | Pratica comune | `MultiMesh` dove un angolo ripete pezzi | Nullo | Sì; il guadagno in ms è della CPU, che oggi non frena |
| 8 | **Meno strati trasparenti e ritagli stretti** su foglie, alghe, reti e schiuma | Studi su fogliame e particelle | Ritagliare le carte sulla forma; controllare la pioggia in primo piano | Nullo | Sì: punti coperti; il guadagno solo sul PC |
| 9 | **Vernici più semplici lontano** (senza rilievo né seconda trama oltre la soglia in cui si vedono) | Pratica comune | Per i materiali delle superfici del porto | Basso, con la soglia giusta | Sì le immagini, no i ms |
| 10 | **Riflessi e rifrazione del mare a metà risoluzione** | Pratica comune per l'acqua | Il mare legge schermo e profondità (`harbour_sea.gdshader`): prima misurarne il costo | Da confrontare | Solo le immagini |
| 11 | **Animazione aggiornata più di rado lontano** | Unreal, Animation Budget Allocator | Serve quando ci saranno molte persone: oggi no | Basso lontano | No |

**Memoria, non fotogrammi:** Godot 4.8, uscito a dicembre 2026, carica le texture a pezzi secondo la distanza. Vale la pena rivedere la [scheda](../../tecniche/fluidita.md#passare-a-godot-48-per-il-caricamento-delle-texture) dopo il giro; cambiare motore è un lavoro a sé.

**Lasciate fuori:** tutto ciò che chiede un motore modificato (visibility buffer, cluster disegnati dalla scheda, ombre a pagine) e le ricostruzioni d'immagine tipo FSR, già trattate il 25/12 e da approvare con un confronto.

## Prove per il PC, dopo il giro

Stessa vista, QHD, Wren e armi, tre giri, al tramonto e di giorno, rimessa per prima. Ogni prova accende o spegne **una** cosa.

1. Ombra di `OpenSky` accesa e spenta: dice quanto vale la candidata 2.
2. Ombra del focolare accesa, spenta, ferma: candidata 1.
3. Ombre delle lanterne accese e spente.
4. Ombre del sole a 130 e 90 m.
5. Filtro `SOFT_ULTRA` contro `SOFT_HIGH`, con ritagli affiancati per Valerio.
6. In una stanza, porto fuori visibile e nascosto: dice quanto valgono 5 e 6.
7. Mare visibile e nascosto.

Spegnere serve solo a pesare la voce: nel gioco entra la versione che non si nota.

## Fonti

Lette (riassunto automatico della pagina, non il testo parola per parola):
- [Shadows Optimizations in Cyberpunk 2077](https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Dybisz_Shadows-Optimizations-in-Cyberpunk-2077.pdf), Dybisz e Witanowski, SIGGRAPH 2021
- [Ghost of Yōtei, approfondimento tecnico](https://blog.playstation.com/?p=411201), PlayStation Blog
- [Overdraw del fogliame](https://app.cinevva.com/blog/2026-05-11-foliage-overdraw), Cinevva, 2026: fonte secondaria, numeri non verificati
- [Godot PR 126557](https://github.com/godotengine/godot/pull/126557), ombre statiche in memoria: solo renderer Mobile, **chiusa senza essere unita**
- [Godot 4.8](https://linuxiac.com/godot-4-8-game-engine-released-with-texture-streaming-native-3d-trails/), Linuxiac: caricamento delle texture a pezzi

Solo trovate, non lette (le attribuzioni in tabella che dipendono da queste vengono dal titolo o dalla conoscenza generale e vanno controllate):
- [Scorrimento delle cascate d'ombra](https://advances.realtimerendering.com/s2012/insomniac/Acton-CSM_Scrolling(Siggraph2012).pdf), Insomniac, SIGGRAPH 2012
- [Rendering di Far Cry 5](https://www.advances.realtimerendering.com/s2018/The%20Challenges%20of%20Rendering%20an%20Open%20World%20in%20Far%20Cry%205%20(With%20Notes).pdf)
- [Rendering di Call of Duty: Infinite Warfare](https://www.activision.com/cdn/research/2017_DD_Rendering_of_COD_IW.pdf)
- [Luce di The Last of Us Part II](https://history.siggraph.org/?p=76961) e [luce indiretta di God of War](https://gdcvault.com/play/1026046/The-Indirect-Lighting-Pipeline-of)
- [Animation Budget Allocator](https://dev.epicgames.com/documentation/unreal-engine/animation-budget-allocator-in-unreal-engine), Unreal

## Reel di Valerio

Nessuno ancora arrivato.
