# Guida alle animazioni

Stato: regola di Valerio del 22/12/2026. Le animazioni, in combattimento e fuori, devono essere **fluide, verosimili, non scattose e di alto impatto visivo**, fatte senza risparmiare sul lavoro. Vale per Wren, per le creature e per ogni nuova mossa.

Una mossa è finita quando passa tutti i controlli qui sotto. La colonna "Come si controlla" dice se lo fa un test o se serve guardare.

## Prima di animare: video veri di riferimento

Regola di Valerio del 29/12/2026 (D-094), per ogni animazione, di Wren e delle creature: si parte da riprese vere dello stesso movimento, non dall'immaginazione. Lo scavalco è stato respinto due volte con pose inventate e approvato alla prima versione fatta sulle riprese.

**Controllo d'ingresso (1/1/2027).** Senza il link al video e i secondi esatti non si apre Blender. Archivi di movimento, scheletri stilizzati e pose scritte a mano non sostituiscono il video e non si mostrano a Valerio ([REGOLE §3](../../docs/REGOLE.md)).

1. **Cercare** riprese vere del movimento: meglio più persone, di lato e di tre quarti. Per una creatura si usa l'animale vero più vicino per forma e peso. Fonti già raccolte: [`docs/ricerche/`](../../docs/ricerche/) (scavalco, salto, camminata). Prima di scaricare qualcosa serve il sì di Valerio.
2. **Controllare la licenza.** Senza una licenza che lo permetta, le riprese servono solo per studiare e misurare: nessun file entra nel gioco o nel repo e nessun movimento si copia.
3. **Scegliere i fotogrammi chiave** (stacco, contatto, passaggio, arrivo) e misurare tempi, angoli delle giunture e punti d'appoggio.
4. **Ricavare le pose dai fotogrammi chiave**, partendo da bacino e peso, poi affiancarle ai fotogrammi veri nella stessa inquadratura. Ogni posa porta il secondo del video da cui viene. Gli angoli si confrontano con quelli naturali (`tools/blender/wren/anima/angoli_gambe.py`).
5. **Guardare ogni giuntura piegata** da vicino, in grigio e vestita, dall'inquadratura in cui la vedrà Valerio, e i vestiti da dietro e di lato.
6. **Mostrare le pose** a Valerio prima di animare, e salvare le fonti in `docs/ricerche/<tema>/README.md`.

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

Il video di consegna è in un ambiente del gioco, da vicino e di tre quarti, anche rallentato: `tools/godot/capture_closeup.gd` per Wren, `tools/godot/capture_spot.gd` per un personaggio fermo nel livello.

## Prima di consegnare

0. Affianca il movimento finito alle riprese di riferimento: stessi tempi, stessi appoggi.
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

Criterio 6: dal 23/12 i sei vestiti con falde hanno le ossa `CLOTH-*` collegate alle molle (`cloth_rig.gd`). I capelli non ne hanno. Creature: con le sessioni che le animano.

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

Nel gioco: `leprecauno` lavora al suo banco di Stillmere (`src/levels/stillmere/cobbler_at_work.gd`) con le clip `Hammer`, `HammerDown`, `HammerUp` e `HammerBow`;
il suono parte sul quadro in cui il martello tocca la suola. Fotogrammi: `production/qa/evidence/creature-pipeline/leprecauno-fate/leprecauno_al_banco.jpg`.

Da fare: ripresa in un ambiente del gioco per le altre nove versioni, quando avranno un posto; criterio 8, quando avranno un attacco vero nel gioco.
