# Wren, modello 3D giocabile (v01)

Aspetto approvato da Valerio il 21/12/2026: variante **H** (volto A, abiti E, sciarpa di G), vedi `assets/art/concept/characters/wren/`.

| | |
| --- | --- |
| File per Godot | `char_wren_v01.glb` (8,4 MB): mesh `Wren` sotto l'armatura `Rig`, 46 clip |
| Altezza | 1,70 m, piedi a z = 0, guarda verso +Z in glTF (come il manichino) |
| Triangoli | 28 000 (budget art direction 25-30k), 1 materiale `M_Wren`, texture colore 2K |
| Scheletro | quello del manichino UAL (CC0, `../mannequin/`): stessi 53 nomi d'osso (`DEF-*`), adattato alle proporzioni di Wren (5,5 teste) e alla sua posa ad A |
| Pesi | calore delle ossa di Blender, al massimo 4 ossa per vertice, normalizzati |
| Animazioni | le 46 clip del manichino trasferite su Wren con gli stessi nomi, quindi `PlayerAnimator` funziona senza modifiche |
| Normal map | nessuna: la texture viene dalla base Hunyuan, decimata conservando le UV; il bake su low poly dava macchie sulla manica sinistra |

## Come si rifà

Serve Blender 5.3.1. In cloud basta il modulo `bpy` (`uv pip install bpy==5.3.1` con Python 3.13) e l'adattatore `scripts/bpy_blender_shim.py`, che imita la riga di comando di Blender in headless (`-b`, `--python`, `--python-expr`, `--`): con `BLENDER_EXE` che punta lì gira anche `tools/creature_pipeline/`. Il render di controllo della pipeline (passo 10) richiede la GPU e in cloud si ferma: i render si fanno con Cycles su CPU.

1. Base grezza Hunyuan 3D v3 (non nel repo, 20 MB): URL in `assets/ai-generated/AI_ASSET_LOG.md`.
2. `tools/creature_pipeline/creature_pipeline.py` con `scripts/wren.toml` fino al passo 9, poi si usa solo `_work/wren_high.blend` (alta, scalata a 1,70 m).
3. Decimazione a 28k conservando le UV (modificatore Decimate, Collapse) sulla mesh alta.
4. `blender -b wren_dec_uv.blend --python scripts/wren_rig.py -- ../mannequin/char_mannequin_ual_v01.glb wren_rigged.blend`
5. `blender -b wren_rigged.blend --python scripts/wren_retarget.py -- ../mannequin/char_mannequin_ual_v01.glb wren_anim.blend`
6. `blender -b wren_anim.blend --python scripts/wren_export.py -- char_wren_v01.glb`

I punti di riferimento dello scheletro (spalle, gomiti, polsi, anche, ginocchia, caviglie) sono in cima a `wren_rig.py`, in metri: se il modello cambia, si correggono lì.

## Limiti noti

- I lembi del cappotto ora seguono soprattutto il bacino (vedi sotto). Nelle pose molto ampie restano piccole compenetrazioni. Il passo successivo, se servirà, è una simulazione a molla in Godot (SpringBoneSimulator3D).
- La borsa segue il bacino, non oscilla.
- Il retarget copia l'orientamento di ogni osso del manichino: le clip con le mani vicine al corpo (Interact, Crouch) possono compenetrare un po' il cappotto.

## Pesi del cappotto e della borsa (21/12/2026)

`scripts/wren_coat_weights.py` corregge i pesi automatici. I pannelli del cappotto e la borsa ora seguono soprattutto il bacino. Il pannello davanti segue di più la gamba, così il ginocchio alzato non lo buca. Si esegue sul .blend animato prima di `wren_export.py`:

```
blender -b char_wren_v01.blend --python scripts/wren_coat_weights.py -- wren_coat.blend
blender -b wren_coat.blend --python scripts/wren_export.py -- char_wren_v01.glb
```

Il confronto prima e dopo è in `production/qa/evidence/wren-equipment/02-cappotto-prima-dopo.jpg`. Le falde laterali restano aperte perché sono modellate così.

## Look e accessori (21/12/2026)

Il mantello rilegato ha tre varianti per le resistenze (meccaniche §6). Ognuna è un `Outfit` in `src/resources/equipment/outfits/` che tinge la tela del corpo e aggiunge il suo accessorio:

| Look | Texture | Accessori |
| --- | --- | --- |
| `outfit_default` (Bound coat) | quella di base | kit del rilegatore |
| `outfit_water` (Oiled coat) | `outfits/T_Wren_BC_water.png`, tela cerata ocra-oliva | kit, cappello di tela cerata |
| `outfit_fever` (Fever-bark coat) | `outfits/T_Wren_BC_fever.png`, tinta ruggine di corteccia | kit, maschera di corteccia |
| `outfit_cold` (Wool coat) | `outfits/T_Wren_BC_cold.png`, lana blu-grigia | kit, berretto di pelliccia |

- `scripts/wren_outfit_variants.py` trova la tela dal colore (chiara e poco satura, ma non rosata come la pelle) e cambia tinta e saturazione mantenendo le ombre.
- `scripts/build_accessories.py` modella gli accessori sulle misure del corpo e li esporta con l'origine sulla testa dell'osso che seguono (`DEF-head`, `DEF-hips`). L'offset dell'`Accessory` annulla la rotazione di riposo dell'osso.
- Sono tutti low poly (200-340 triangoli) e usano solo materiali a colore pieno.

Accessori dei nuovi look (22/12/2026): `accessories/acc_cedar_cowl.glb` (`DEF-spine.003`), `acc_narrows_hat.glb` (`DEF-head`), `acc_scriven_case.glb` (`DEF-hips`). Base Hunyuan dalla tavola multivista, preparata con `scripts/prepare_accessory_v3.py` (opzioni `--cut-below` e `--drop-cord` per il cappello) e texture 4K dalla pipeline (`accessories/pipeline/*.toml`).

Limiti: la tela delle maniche e dei pantaloni ha una tinta più rosata, quindi resta per lo più chiara e cambia colore soprattutto il cappotto. Cappello e berretto coprono i capelli, che però non si schiacciano sotto.

## Un solo volto e mani sulle ossa (22/12/2026)

I sette vestiti (`outfits/wren_outfit_*.glb`) hanno ora **la stessa testa**, ricavata dal concept: metodo, ordine degli script e limiti in [`scripts/head_from_base/README.md`](scripts/head_from_base/README.md). Vale anche per i vestiti futuri.

**Mani.** Nelle basi dei vestiti le braccia erano circa 8 cm più corte dello scheletro: le punte delle dita finivano dove cominciano le ossa delle dita, il pugno non si chiudeva e le armi sembravano fluttuare. `scripts/fix_hands.py`:

- porta nocche, dita, pollice e polso sulle ossa a riposo; la mano non cambia taglia, l'allungamento è distribuito da spalla a polso;
- rifà i pesi di `DEF-hand`, `DEF-f_*` e `DEF-thumb` (`.01`-`.03`), sinistra e destra. Lo scheletro non cambia, quindi una presa regolata su `DEF-hand` vale per tutti i vestiti;
- dà al palmo la tinta del dorso e toglie le macchie nere fra pollice e indice;
- corregge le normal map che puntano dentro la superficie, su tutto il vestito;
- aggancia alla cintura la reticella di water, che prima seguiva il braccio.

Prove: `production/qa/evidence/wren-volto/` (file da 10 a 15). Limiti: in scriven medio e anulare sono fusi alla base e si piegano insieme.

## Stoffe senza strappi (23/12/2026)

I pesi automatici avevano macchie e salti: da fermi non si vedeva, nei colpi tracolla, falde e pantaloni si tiravano come stracci. I sette vestiti hanno pesi nuovi (fino a otto ossa per vertice) e i cappotti hanno le ossa `CLOTH-*` per le molle di `cloth_rig.gd`. Forma e UV non cambiano. Ordine degli script, da rispettare anche per un vestito nuovo:

1. `heal_patch.py` (fever, default, narrows e la manica di cold) o `fix_cuff.py` (scriven): ritocchi alla texture;
2. `add_cloth_bones.py`: ossa delle falde, non serve a cedar. Riconosce le falde dai pesi vecchi, quindi va prima del passo 3;
3. `fix_strain_weights.py`: pesi nuovi e nomi `T_*` alle texture del viso, che la cache della CI altrimenti scarta;
4. `add_lap_bones.py`: solo i cinque cappotti, ossa `CLOTH-lap`, `CLOTH-knee` e `CLOTH-leg`. Con la coscia oltre i 60 gradi `coat_lap.gd` porta la falda davanti sulla coscia, così il ginocchio non la buca (accovacciata, capriola, atterraggio, affondi). Sotto quell'angolo non cambia nulla. Un vestito senza queste ossa funziona come prima;
5. `tools/pipelines/glb_webp.py`: texture in WebP. I sette vestiti passano da 367 a 183 MB.

Prova: `tools/godot/capture_cloth_motion.tscn` mostra i vestiti in movimento con le molle attive, con qualunque clip. Un vestito nuovo si guarda qui almeno in `combat/Blade_Cut2:0.25`, `combat/Blade_Cut3:0.185`, `Sprint:0.25` e `Roll:0.35`, davanti e dietro. Immagini in `production/qa/evidence/wren-stoffe/`.

Limiti: accovacciandosi il ginocchio esce dalle falde davanti (succedeva anche prima) e su water si apre un taglietto dietro; triangoli chiari fra le cinture di cold; una lieve tinta azzurra al polsino di scriven.
