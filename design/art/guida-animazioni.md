# Guida alle animazioni

Stato: regola di Valerio del 22/12/2026. Le animazioni, in combattimento e fuori, devono essere **fluide, verosimili, non scattose e di alto impatto visivo**, fatte senza risparmiare sul lavoro. Vale per Wren, per le creature e per ogni nuova mossa.

Una mossa è finita quando passa tutti i controlli qui sotto. La colonna "Come si controlla" dice se lo fa un test o se serve guardare.

## Criteri

| # | Criterio | Soglia | Come si controlla |
| --- | --- | --- | --- |
| 1 | **Nessuno scatto** fra un fotogramma di fisica e il successivo | nessun osso (dita escluse) ruota più di 100° in 1/60 s | `tests/integration/player/test_animation_smoothness.gd` |
| 2 | **Transizioni sfumate** fra tutte le mosse | ogni cambio passa da un crossfade (0,06-0,2 s); mai un taglio | `PlayerAnimator.XFADE_INTO`; criterio 1 |
| 3 | **Anticipazione, impatto e recupero** si leggono | il gesto visibile cade nella finestra attiva del colpo; un finale dura almeno 0,9 s; la clip non va oltre 2x, salvo colpi rapidi | filmato alla distanza di gioco |
| 4 | **Posa riconoscibile** per ogni stato | parata, mira, inchino e simili si distinguono dall'attesa anche di spalle (almeno un osso a più di 30°) | test sulla guardia; filmato |
| 5 | **Peso e appoggio**: i piedi non scivolano | velocità del passo legata alla velocità vera, fra 0,5x e 2x | `gait_time_scale` e suo test; filmato |
| 6 | **Seguito** di vestiti, capelli e corda | si muovono dopo il corpo e si fermano dopo di lui | filmato ravvicinato |
| 7 | **Scia** dell'arma a pennellata di luce | mezzaluna sottile, attaccata alla lama, piena al filo, sfumata verso la coda, bordo d'inchiostro | `tests/unit/feedback/test_weapon_trail.gd`; filmato |
| 8 | **Impatto** dosato | fermo d'impatto, scossa e particelle secondo il livello del colpo (`combat_feedback.gd`), disattivabili dall'accessibilità | filmato con colpo a segno |

Il video di consegna è in un ambiente del gioco, da vicino e di tre quarti, anche rallentato: `tools/godot/capture_closeup.gd`.

## Prima di consegnare

1. Fai girare i test dei criteri 1, 4 e 7.
2. Registra un filmato **prima e dopo** alla distanza di gioco e mettilo in `qa/` nella cartella condivisa.
3. Se una clip non passa, correggila. Una clip nuova a pagamento richiede prima il sì di Valerio e il controllo della riserva di 100 crediti.

## Stato di Wren al 22/12/2026

| Mossa | Esito |
| --- | --- |
| Catena delle lame e colpo pesante | passa 1-3, 7 e 8 (il nemico arretra quando è colpito) |
| Parata | passa 1 e 4 (posa di guardia da `Punch_Enter`) |
| Schivata e rotolata | passa 1; l'avambraccio gira fino a circa 90° nel primo istante, vicino al limite |
| Corsa, scatto e arresto | passa 1 e 5 |
| Asta e fionda | guardate da vicino, nessuno scatto visibile; la scia dell'asta è accorciata e segue l'arco (controllata con i test, da rivedere in filmato) |

Da fare: criterio 6. Il GLB di Wren non ha ossa per falde del cappotto, corda e capelli; le aggiunge il thread del modello, poi vanno collegate alle molle (`cloth_rig.gd`). Creature: con le sessioni che le animano.

## Lame di Wren: clip di combattimento (22/12/2026)

- Guardia, tre colpi e passo indietro stanno in `char_wren_blade_combat.glb` (solo scheletro e clip), scritti da `scripts/wren_blade_combat.py`: pose chiave unite da una curva continua, mani guidate dal petto, piedi da terra.
- Presa: il manico sta nel palmo (`PoleSocket` -0,028; 0,042; 0), pugno chiuso a 70/80/55 gradi, pollice sopra le prime due dita. Si controlla in primo piano, posa per posa.
- Pose basse e larghe in guardia, affondi lunghi, braccio libero che bilancia. Il video di riferimento generato serve a scegliere le pose; non diventa animazione da solo.
- Da fare: camminata e corsa con la lama, le altre armi, corda al fianco ancora rigida.

## Stato di leprecauni e fate al 22/12/2026

| Clip | Esito |
| --- | --- |
| Tutte, dieci corpi | passa 1 e 2 (`tests/integration/creatures/test_small_folk_clips.gd`, dissolvenza 0,2 s); passa 4 per la resa |
| Walk e Run | passa 5: il piede in appoggio scivola al massimo 3 mm |
| Attack | passa 3: carica fino a 0,46 s, colpo a 0,60 s, recupero fino a 1,3 s |
| Barbe, gonne, tenda, monete, sacco, boccioli | passa 6 nel filmato in Godot (`production/qa/evidence/creature-pipeline/leprecauno-fate/*_clip_godot.jpg`, video in `creature-test/animazioni/` nella cartella condivisa) |

Da fare: ripresa da vicino in un ambiente del gioco (il filmato attuale è su un terreno di prova); criterio 8, quando avranno un attacco vero nel gioco.

### Guardia e tre colpi ricalcati da video (22/12/2026)

Le pose di `Blade_Guard_Loop` e `Blade_Cut1/2/3` vengono da un video di riferimento: lo scheletro di Wren è stato adattato
ai punti articolari di ogni fotogramma (`wren_blade_reference.json`, errore medio circa 6 px su 720p), la direzione della
lama è stata segnata a mano sull'immagine, e `wren_blade_combat.py` ridistribuisce i fotogrammi sui tempi di gioco.
Filo e limite del polso restano quelli approvati (il polso arriva a circa 40°). Non riprodotti: la lama dietro la schiena
alla fine del primo colpo e l'affondo finale del video. Per la prossima arma lo script di adattamento va ripulito e
messo nel repository.
