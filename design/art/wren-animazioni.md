# Wren: clip di andature, schivata e fionda (seconda ondata)

> Responsabile: sessione Wren (scheletro, clip nel modello, Blender). Il codice in Godot
> (animator, buffer, cancel, tasti, mirino, camera) resta alla sessione Prototipo.
> Piano di riferimento: "Piano: animazioni e controlli di Wren dopo il playtest" (PR 3, 4 e 5).
> Data: 21/12/2026.

## Da dove vengono

Le fonti gratuite del piano (Universal Animation Library 2 di Quaternius e Mixamo) non si
raggiungono da questo ambiente: la rete blocca itch.io e mixamo.com. Su GitHub c'è solo la
prima versione della libreria, cioè le 46 clip che Wren ha già.

Quindi le clip nuove vengono dalla **libreria animazioni di Higgsfield** (strada A del piano):

1. La mesh di Wren in posa A (`wren_static.glb`) va a `3d_rigging` con un'animazione del catalogo.
2. Higgsfield rigga la mesh di Wren e applica la clip. Lo scheletro Meshy ha 24 ossi e niente dita.
3. `scripts/wren_meshy_retarget.py` trasferisce la clip sugli ossi `DEF-*`. I due scheletri sono
   adattati alla stessa mesh nella stessa posa di riposo. Per questo ogni osso copia la rotazione
   del suo corrispondente rispetto al riposo, senza correzioni di proporzione. Il bacino si scala
   sulla lunghezza della gamba (0,89–0,90). Le dita prendono la posa della clip vecchia
   corrispondente.
4. `scripts/wren_clips_assemble.py` sostituisce le clip con lo stesso nome nel modello e crea
   `Sprint_Start`.
5. `scripts/wren_weapon_clips.py` rifà le clip della fionda (`WREN_CLIPS_ONLY=Sling_Aim,Sling_Throw`).
6. `scripts/wren_clips_export.py` esporta `char_wren_v01.glb`.

Ogni clip è registrata in `assets/ai-generated/AI_ASSET_LOG.md`, anche le otto scartate.
In tutto 15 clip a 8 crediti, cioè 120 crediti, dentro il budget approvato (120–190).

## Le clip

Tempi a 24 fps nel file. Godot le importa a 30 fps.

| Clip | Fonte | Durata | Note per il codice |
|---|---|---|---|
| `Walk_Loop` | Quick_Walk (115) | 1,00 s, 24 frame | sul posto; **velocità di riferimento 1,28 m/s** |
| `Jog_Fwd_Loop` | Run_02 (14) | 0,71 s | sul posto; **3,47 m/s** |
| `Sprint_Loop` | Lean_Forward_Sprint (509) | 0,58 s | sul posto, busto in avanti; **3,86 m/s** |
| `Sprint_Start` | fusione Idle_Loop → Sprint_Loop | 0,29 s, 7 frame | finisce esattamente sul primo frame di `Sprint_Loop` |
| `Sprint_Stop` | Sprint_and_Sudden_Stop (531) | 0,38 s | frenata con busto all'indietro; poi fondere su `Idle_Loop` |
| `Dodge_Left` | Stand_Dodge_3 (164) | 0,42 s | balzo laterale in guardia, sul posto (lo spostamento lo fa il codice) |
| `Dodge_Right` | specchio di `Dodge_Left` | 0,42 s | come sopra |
| `Dodge_Back` | Step_Back (543) | 0,38 s | passo indietro in guardia, sul posto |
| `Dodge_Fwd` | `Dodge_Back` al contrario | 0,38 s | passo avanti, sul posto |
| `Roll` | Roll_Dodge (158) | 0,88 s | capriola in avanti, sul posto; in piedi da circa 0,7 s |
| `Roll_RM` | come `Roll` | 0,88 s | lo spostamento (2,1 m in avanti) sta sull'osso `root`, come la Roll_RM di prima |
| `Sling_Aim_Loop` | pose chiave (script) | 1,00 s, 24 frame | braccio destro sopra la testa, due giri al secondo; il sinistro indica il bersaglio |
| `Sling_Aim_Walk_Loop` | pose chiave su `Walk_Loop` | 1,00 s, 24 frame | stesso busto, gambe della camminata in fase con `Walk_Loop` |
| `Sling_Throw` | pose chiave (script) | 0,46 s, 11 frame | parte dal primo frame di `Sling_Aim_Loop`; **rilascio al frame 4 (0,17 s)** |

### Velocità di riferimento e passo allineato

La velocità di riferimento è quella a cui il piede d'appoggio non scivola, già misurata sulle
gambe di Wren. Per eliminare lo scivolamento, il codice imposta la velocità di riproduzione così:
`time_scale = velocità reale / velocità di riferimento`.

Con le velocità attuali del gioco servono questi fattori:

| Andatura | Velocità del gioco | Riferimento | Fattore |
|---|---|---|---|
| camminata | 1,8 m/s | 1,28 m/s | 1,4× |
| passo veloce | 4,5 m/s | 3,47 m/s | 1,3× |
| corsa | 7,5 m/s | 3,86 m/s | 1,9× |

Le gambe di Wren sono corte (bacino a 0,74 m), quindi la corsa a 7,5 m/s si vede quasi al doppio
della velocità. **Da decidere alla sessione Prototipo:** accettare il fattore, oppure scendere a
circa 5,5–6 m/s, dove il fattore torna sotto 1,5×.

### Differenze dal piano

- **Capriola 0,88 s invece di 0,55 s.** La capriola catturata dura così alla velocità naturale.
  Sotto i 0,8 s finisce con Wren ancora a terra. Per un recupero più rapido si può aprire il cancel
  quando Wren è in piedi (circa 0,7 s).
- **Schivate 0,38–0,42 s invece di 0,3 s.** Sono tagliate, non accelerate, come chiede il piano.
  Il cancel a 0,2 s resta possibile.
- **`Dodge_Fwd` è `Dodge_Back` al contrario.** Nella libreria non c'è un passo avanti rapido: i
  passi in guardia (Walk_Fight) durano 0,8 s. Se in gioco si nota, è la prima clip da sostituire.
- **Fionda con pose chiave.** La libreria non ha una fionda che gira sopra la testa, e
  Over_Shoulder_Throw è una proiezione da lotta. La strada B del piano (video più motion capture)
  non si può fare da qui, perché nessun servizio di cattura è raggiungibile. Le pose chiave sono
  più fitte di prima: un tasto per frame lungo la rotazione. Il pugno destro gira su un cerchio
  sopra la testa, con la corda verso l'esterno, così la fionda appesa al pugno descrive un cerchio
  largo. Il verso è quello giusto per il rilascio in avanti: il sasso passa sul lato destro andando
  avanti.

## Prove

- Fogli di controllo (vista laterale e frontale): `production/qa/evidence/wren-animazioni/`.
- Test del giocatore e dell'equipaggiamento in Godot: vedi la PR.

## Terza ondata (21/12/2026): parkour, arco, oggetti, colpi subiti

Undici clip dalla libreria Higgsfield (`3d_rigging` sulla mesh statica di Wren, 8 crediti ciascuna), ritargettate con `scripts/wren_meshy_retarget.py`. Job e id di libreria in `assets/ai-generated/AI_ASSET_LOG.md`. L'import di Godot toglie `_Loop` dal nome e accende il ciclo: in gioco `Climb_Loop` si chiama `Climb` e `Ledge_Hang_Loop` si chiama `Ledge_Hang`.

| Nome in Godot | Libreria | Opzioni del ritarget | Durata | Note |
| --- | --- | --- | --- | --- |
| `Vault` | 428 | `--pin` | 0,833 s | percorre 2,63 m in avanti; bloccata sull'origine, lo spostamento lo dà il controller |
| `Ledge_Hang` | 482 | `--range 1.3 1.9 --wholeloop --pin` | 0,583 s, ciclo | appeso al bordo con le due mani |
| `Ledge_Climb` | 444 climbing_up_wall | | 2,0 s | dal bordo alla cima |
| `Climb` | 438 Ladder_Climb_Loop | `--loop` | 1,542 s, ciclo | scala o parete |
| `Slide` | 516 | `--pin` | 1,5 s | percorre 4,94 m; bloccata sull'origine |
| `Bow` | 41 | `--range 0 5.0` | 5,0 s | tende e scocca |
| `PickUp` | 276 | `--range 0 3.0` | 3,0 s | si china e raccoglie |
| `Use_Tool` | 342 Stand_and_Drink | `--range 0 6.5` | 6,5 s | usare un oggetto di consumo |
| `Hit_Front` | 178 | `--pin` | 1,625 s | colpo da davanti |
| `Hit_Back` | 179 | | 1,167 s | colpo da dietro |
| `Knock_Down` | 187 | `--pin` | 2,5 s | a terra; la clip partiva a 1,17 m dall'origine |

Fogli di controllo: `production/qa/evidence/wren-clip/`. Il collegamento all'AnimationTree è del thread del prototipo.

## Quarta ondata (22/12/2026): due colpi di lama

Due clip dalla libreria Higgsfield (`3d_rigging`, 8 crediti ciascuna), ritargettate con `scripts/wren_meshy_retarget.py`. La lama sta nella mano destra e il palmo sinistro resta libero. Job in `assets/ai-generated/AI_ASSET_LOG.md`.

| Nome in Godot | Libreria | Opzioni del ritarget | Durata | Note |
| --- | --- | --- | --- | --- |
| `Blade_Backhand` | 97 Left_Slash | `--pin --inplace --range 0.83 1.92` | 1,083 s | fendente di rovescio, da sinistra a destra davanti al corpo. La clip intera è dritto più rovescio: il taglio parte con la mano già caricata a sinistra, quindi si incatena dopo `Blade_Attack` |
| `Blade_Spin` | 238 Axe_Spin_Attack | `--pin --inplace --range 0 1.9`, poi `scripts/wren_free_hand.py --window 7 22 --ease 5 --ref 0` | 1,875 s | colpo circolare finale con un giro completo. L'originale impugna l'ascia a due mani: il braccio sinistro torna alla posa del fotogramma 0 durante la carica (mani a 0,56 m invece di 0,20 m) |

Fogli di controllo: `production/qa/evidence/wren-clip/05-blade-backhand.jpg` e `06-blade-spin.jpg`. Il collegamento all'AnimationTree e la catena delle combo sono del thread del prototipo.

## Andature da cattura del movimento (23/12/2026, scelta di Valerio)

`combat/Gait_Walk`, `Gait_Jog` e `Gait_Sprint` sostituiscono le clip di libreria per camminata, jogging e scatto.
Sono un ciclo delle prove CMU 07_01, 35_17 e 127_06, ritagliato da `scripts/wren_mocap_extract.py`
(`wren_mocap_gaits.json`) e adattato allo scheletro di Wren da `scripts/wren_blade_combat.py`. La falcata di
jogging e scatto è allungata (1,4 e 1,5) e lo scatto raddrizzato di 14 gradi. Velocità naturali: 1,6, 3,0 e 3,9 m/s.

Dalla stessa fonte, come pose singole (`combat/Move_*`): frenata (127_05), capriola in tuffo (127_23),
stacco e atterraggio (16_03) e volo con le gambe raccolte (127_25). Il salto da fermo sul posto ora passa
davvero dallo stato di salto: prima le gambe continuavano a correre in aria. Per le partenze non c'è una
clip (Wren è a piena velocità in pochi istanti e scivolerebbe): il busto si inclina con l'accelerazione.
Le svolte usano l'inclinazione in curva già presente in `player.gd`.

Sciarpa, borse e falde non hanno ossa proprie: il ritardo di stoffe e oggetti non si può animare con le clip.

### Secondo giro (23/12): salto, capriola, frenata, posa da fermo

- `Stand_Armed_Loop` (CMU 137_28): posa da fermo rilassata per le armi impugnate con una mano; sostituisce le pose a ginocchia piegate con la mano sinistra che stringeva l'aria (l'effetto "braccio di gomma").
- Salto da fermo (13_11): `Move_Jump_Start`, `Move_Jump`, `Move_Land`. Rifinitura a mano sopra la cattura: gambe raccolte in volo (`TUCK`), braccia alzate di più (`ARM_RAISE`), discesa dei fianchi amplificata in carico e atterraggio (`DEEPEN`), schiena che si piega (`CROUCH_LEAN`).
- Salto in corsa (49_05): `Move_Jump_Run_Start`, `Move_Jump_Run`, `Move_Land_Run`, stacco su una gamba e falcata aperta.
- Capriola (127_23, 75-190) e frenata (127_20, 92-140) con finestre più strette.
- Mani: vuote rilassate (gradi per falange in `RELAXED_BEND`), pugno pieno solo sulla mano dell'arma.
- Se Godot non reimporta il pacchetto dopo la ricostruzione, cancellare `.godot/imported/char_wren_blade_combat.glb-*` prima di `--import`.

## Candidate da librerie fatte a mano e da 100STYLE (23/12/2026, non ancora nel gioco)

Sono in concorso nel banco di confronto comune; entrano nel gioco solo se vengono scelte.

- `scripts/wren_pro_retarget.py` con `wren_pro_clips.json`: salti, atterraggi, capriola e andature da Universal Animation
  Library 1 e 2 (Quaternius) e Mesh2Motion, tutte CC0. Piedi piantati con IK, gomiti e ginocchia tenuti nel loro piano,
  torsione dell'avambraccio limitata, dita in posa rilassata. Le braccia dei salti sono ridisegnate con pose chiave.
- `scripts/wren_pro_brake.py` e `wren_pro_brake_fast.py`: frenate da 100STYLE (Ian Mason e altri, CC BY 4.0).
  **Se una di queste entra nel gioco, il credito a 100STYLE va nei titoli di coda e in `docs/third-party/art-assets.md`.**

Tempi: il salto del gioco sale in circa 0,5 s e scende in 0,4 s. Oggi l'animator comprime lo stacco in 0,25 s
(`DEFAULT_TIMES`), e così qualunque clip di salto diventa uno scatto: servono circa 0,5 s per lo stacco e 0,45 s
per l'atterraggio.

Velocità naturali misurate: jogging 4,0 m/s, scatto 4,7 m/s (vicine ai 4,5 e 6 del gioco); le camminate di libreria
vanno da 0,5 a 0,9 m/s, troppo lente per i 1,8 del gioco.

Fonti e licenze: `docs/tech/ricerca-animazioni-wren-2026-12.md`.

Se cambiano le proporzioni dello scheletro, si rifà tutto dagli script: `wren_pro_retarget.py wren_pro_clips.json`, poi
`wren_pro_brake_fast.py` e una passata `wren_pro_retarget.py wren_pro_brake_fix.json` (`PRO_BRAKE` è il GLB appena
uscito) che rimette le ginocchia nel loro piano e le dita a riposo. `PRO_M2M`, `PRO_UAL1` e `PRO_UAL2` indicano le librerie.

- Criteri nuovi (PR 603): nelle andature la mano resta in linea con l'avambraccio (3°), il ginocchio resta sopra la linea anca-caviglia (1 cm); frenata con piede avanzato e busto indietro di 17°.

## Da migliorare: estrazione delle armi (richiesta di Valerio, 24/12/2026)

Difetti visti nei gesti attuali (`Draw_*`, `Stow_*`), correggibili senza crediti:

- il braccio si apre di lato quasi disteso invece di passare sopra la spalla;
- busto, testa e peso restano fermi;
- con l'arco la mano destra va dietro la spalla e l'arco compare nella sinistra.

Clip di riferimento Higgsfield (`seedance_2_0_mini`, 720p, 5 s, 5 crediti l'una, non ancora approvate): schiena a una mano,
schiena a due mani (aste, balestra), arco, fianco (fionda). Due riprese per gruppo: 40 crediti. Doppie lame a parte: 10.
