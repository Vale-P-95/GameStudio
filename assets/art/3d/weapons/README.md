# Pezzi d'arma modulari

Ogni `WeaponPart` (`src/resources/weapons/parts/*.tres`) ha nel campo `visual` il suo modello GLB, preso da `parts/`. `WeaponVisual` (`src/gameplay/player/equipment/weapon_visual.gd`) monta l'arma a partire dai pezzi. `EquipmentRig` la aggancia a Wren: l'arma attiva va in mano, le altre armi da mischia sulla schiena e quella a distanza sul fianco.

## Convenzioni

- L'unità è il metro. In Blender l'asse dell'arma è +Y, che in Godot diventa -Z dopo l'export Y-up.
- L'origine di un **Haft** (manico) è il punto della presa. Il manico contiene due empty: `HeadSocket` (dove inizia la testa) e `BindingSocket` (dove sta la legatura).
- **Head** (testa) e **Binding** (legatura) partono dalla propria origine e crescono lungo +Y.
- Stile v03 (23/12/2026, `scripts/build_weapon_parts_v3.py` con `scripts/weapon_kit.py`): lame forgiate con filo, sguscia e tacche, corde ritorte, cuoio sovrapposto e cucito, rivetti e maglie di catena modellati. Da 2.000 a 46.000 triangoli a pezzo, con i LOD di Godot. Stessi nomi e stessa presa della v02; le lame corte ora portano il filo in alto (+Y in Godot).
- I GLB non hanno texture. Portano UV in metri e quattro maschere nel colore dei vertici (R spigolo consumato, G aria aperta, B sporco, A acciaio molato). `scripts/build_weapon_surfaces.py` dipinge le superfici ripetibili di `surfaces/` (60-140 px per centimetro d'arma) e `scripts/link_weapon_materials.py` scrive i materiali di `src/resources/weapons/surfaces/` e li collega ai GLB: i colori si cambiano nella sua tabella, non nei `.tres`.
- La legatura di un innesto è il nodo `Tie`: `WeaponVisual` lo scala al raggio del manico.
- Le armi intere di `hero/` tengono la loro texture 4K; `weapon_hero.gdshader` dà metallo e graffi alle parti grigie.

## Pezzi e innesti (v01)

Ci sono tutti i 35 pezzi e i 16 innesti del catalogo delle meccaniche (`design/mechanics/data/armi-oggetti.json`). Il foglio di riepilogo è in `production/qa/evidence/wren-equipment/03-pezzi-e-innesti-v01.jpg`.

| Pezzo | Nome nel catalogo | Tipo | Famiglie | Tag e resa |
| --- | --- | --- | --- | --- |
| `wpn_head_iron_cap.glb` | Puntale di ferro | head | pole | pesante |
| `wpn_head_billhook.glb` | Lama di roncola | head | pole | affilato, uncinato |
| `wpn_head_pitchfork.glb` | Rebbi di forcone | head | pole | spinato |
| `wpn_head_reed_knife.glb` | Coltellaccio da canne | head | blade | affilato, leggero |
| `wpn_head_sickle.glb` | Falcetto | head | blade | affilato, uncinato |
| `wpn_head_serpent_blade.glb` | Lama dalla coda del serpente | head | blade | affilato, pesante |
| `wpn_head_binder_awl.glb` | Punteruolo e coltello da rilegatore | head | twin | affilato, leggero |
| `wpn_head_needle_cutter.glb` | Ago e tranciafilo | head | twin | affilato, spinato |
| `wpn_head_binder_mallet.glb` | Testa di maglio da rilegatore | head | maul | pesante |
| `wpn_head_paper_pestle.glb` | Pestello da cartiera | head | maul | pesante, impermeabile |
| `wpn_head_threshing_bar.glb` | Battitoio da trebbiatura | head | flail | pesante |
| `wpn_head_chain_weight.glb` | Peso con punte | head | flail | pesante, spinato |
| `wpn_head_harpoon.glb` | Arpione da pescatore | head | hook | uncinato, spinato |
| `wpn_head_grapnel.glb` | Rampino | head | hook | uncinato, pesante |
| `wpn_head_river_stone.glb` | Sassi di fiume | head | sling | pesante |
| `wpn_head_clay_shot.glb` | Pallottole d'argilla | head | sling | leggero |
| `wpn_head_hunting_bolt.glb` | Dardi da caccia | head | crossbow | affilato |
| `wpn_head_barbed_bolt.glb` | Dardi uncinati | head | crossbow | spinato, uncinato |
| `wpn_haft_ash_pole.glb` | Pertica di frassino | haft | pole | flessibile |
| `wpn_haft_oak_pole.glb` | Asta di quercia | haft | pole, maul | pesante |
| `wpn_haft_reed_bundle.glb` | Fascio di canne legate | haft | pole, blade | leggero, flessibile |
| `wpn_haft_short_oak.glb` | Manico corto di quercia | haft | blade, twin, maul | pesante |
| `wpn_haft_bone_grip.glb` | Impugnatura d'osso di bue | haft | blade, twin | leggero |
| `wpn_haft_iron_chain.glb` | Catena di ferro | haft | flail, hook | pesante, flessibile |
| `wpn_haft_hemp_rope.glb` | Corda di canapa | haft | flail, hook | flessibile, leggero |
| `wpn_haft_leather_strap.glb` | Cinghia di cuoio | haft | sling | flessibile |
| `wpn_haft_forked_stick.glb` | Fionda a bastone | haft | sling | leggero |
| `wpn_haft_hunting_stock.glb` | Calcio da caccia | haft | crossbow | pesante |
| `wpn_haft_light_stock.glb` | Calcio leggero di tiglio | haft | crossbow | leggero |
| `wpn_binding_waxed_cord.glb` | Filo cerato | binding | tutte | flessibile, impermeabile |
| `wpn_binding_leather_wrap.glb` | Fascia di cuoio | binding | tutte | flessibile |
| `wpn_binding_glue_rope.glb` | Colla e corda | binding | tutte | pesante |
| `wpn_binding_iron_bands.glb` | Fascette di ferro | binding | tutte | pesante |
| `wpn_binding_tarred_hemp.glb` | Canapa catramata | binding | tutte | impermeabile, pesante |
| `wpn_binding_sinew_twist.glb` | Tendine ritorto | binding | tutte | flessibile, spinato |
| `wpn_graft_hodag_spine.glb` | Spina dell'hodag | innesto | tutte | spinato |
| `wpn_graft_kappa_gift.glb` | Dono del kappa: tazza d'acqua di fiume | innesto | tutte | impermeabile |
| `wpn_graft_tarantasio_scale.glb` | Scaglia di Tarantasio | innesto | tutte | pesante, impermeabile |
| `wpn_graft_lead_weight.glb` | Contrappeso di piombo | innesto | tutte | pesante |
| `wpn_graft_heron_feather.glb` | Penna d'airone | innesto | tutte | leggero |
| `wpn_graft_beeswax.glb` | Cera d'api | innesto | tutte | impermeabile |
| `wpn_graft_pitch.glb` | Pece | innesto | tutte | pesante |
| `wpn_graft_pike_tooth.glb` | Dente di luccio | innesto | tutte | spinato |
| `wpn_graft_cedar_resin.glb` | Resina di cedro | innesto | tutte | impermeabile, flessibile |
| `wpn_graft_cedar_trace.glb` | Traccia del Warden di Cedar Deep (da definire) | innesto | tutte | flessibile |
| `wpn_graft_plains_trace.glb` | Traccia del Warden delle Hollow Plains (da definire) | innesto | tutte | pesante |
| `wpn_graft_vales_trace.glb` | Traccia del Warden delle Eight Vales (da definire) | innesto | tutte | affilato |
| `wpn_graft_narrows_trace.glb` | Traccia del Warden dei Narrows (da definire) | innesto | tutte | impermeabile |
| `wpn_graft_floe_trace.glb` | Traccia del Warden del Floe (da definire) | innesto | tutte | leggero, affilato |
| `wpn_graft_copper_wire.glb` | Filo di rame avvolto | innesto | tutte | flessibile |
| `wpn_graft_ox_horn.glb` | Corno di bue inciso | innesto | tutte | pesante, spinato |

I tag guidano la resa: i pezzi impermeabili (pece, cera, resina) sono lucidi e quelli di metallo sono metallici. Le cinque tracce dei Warden usano per ora un solo gettone macchiato d'inchiostro, perché il loro design non è ancora definito.

Ogni manico ha tre empty `GraftSocket1..3` attorno alla legatura. `WeaponVisual` lega lì gli innesti, nell'ordine di `Weapon.grafts`. Gli attrezzi doppi (twin) vanno in entrambe le mani: l'`EquipmentRig` mette una seconda copia sull'osso `DEF-hand.L`.

Per rifarli:

```
python scripts/build_weapon_parts_v3.py parts        # serve bpy; un nome in coda rifà solo quel pezzo
python scripts/build_weapon_surfaces.py surfaces
python assets/art/3d/weapons/scripts/link_weapon_materials.py   # dalla radice, dopo il primo import in Godot
```

## Armi intere dai concept (`hero/`, 21/12/2026)

Un modello intero per famiglia, fatto dal concept Higgsfield con il metodo delle creature (riferimento pulito, Hunyuan 3D v3, `tools/creature_pipeline` con texture 4K). `scripts/prepare_hero_weapon.py -- <in.glb> <out.glb> --length L --grip G` mette l'impugnatura all'origine e la testa su +Y. Se un'arma ha `hero_scene_path`, `WeaponVisual` usa il modello intero al posto dei tre pezzi e lo gira di 90°, così la testa guarda -Z come i pezzi (E-27). `hero_roll_degrees` lo ruota sul proprio asse se il filo sta dal lato sbagliato rispetto al colpo; `trail_span` dice dove inizia e finisce la scia.

| File | Lunghezza | Impugnatura (frazione dal fondo) | In uso |
| --- | --- | --- | --- |
| `wpn_hero_halberd.glb` | 2,0 m | 0,32 | `pole_billhook.tres` |
| `wpn_hero_sling.glb` | 0,37 m | passante della cintura | `leather_sling.tres`, sul fianco |
| `wpn_hero_sling_hand.glb` | 0,70 m | al centro dell'impugnatura | `src/gameplay/player/equipment/sling_hand.tscn`, in mano mentre si mira |
| `wpn_hero_sword.glb` | 0,95 m | 0,12 | — |
| `wpn_hero_knife.glb` | 0,28 m | 0,18 | — |
| `wpn_hero_awl.glb` | 0,22 m | 0,30 | — |
| `wpn_hero_maul.glb` | 1,0 m | 0,15 | — |
| `wpn_hero_flail.glb` | 0,8 m | 0,15 | — |
| `wpn_hero_grapnel.glb` | 1,5 m | 0,20 | — |
| `wpn_hero_crossbow.glb` (in gioco dalla scena `hunting_crossbow.tscn`: arco in avanti, scala 0,8) | 0,75 m | 0,35 | — |
| `wpn_hero_punt_pole.glb` | 2,1 m | 0,32 | — (`punt_pole.tres` resta modulare: è l'arma dei test e del banco) |
| `wpn_hero_serpent_blade.glb` | 0,95 m | 0,12 | `serpent_blade.tres` (testa `head_serpent_blade`, impugnatura d'osso, fascia di cuoio) |
| `wpn_hero_marsh_fork.glb` | 1,9 m | 0,32 | `marsh_fork.tres` (testa `head_pitchfork`, asta di frassino, filo cerato) |
| `wpn_hero_mill_pestle.glb` | 1,15 m | 0,16 | — (testa `head_paper_pestle`, famiglia `maul` non ancora giocabile) |
| `wpn_hero_needle_cutter.glb` | 0,38 m | 0,18 | — (testa `head_needle_cutter`, famiglia `twin` non ancora giocabile) |
| `wpn_hero_sickle.glb` | 0,58 m | 0,16 | `reed_sickle.tres` (testa `head_sickle`, manico corto di quercia, filo cerato) |
| `wpn_hero_harpoon.glb` | 1,6 m | 0,22 | — (testa `head_harpoon`, famiglia `hook` non ancora giocabile) |

Le ultime sei (21/12/2026) vengono da tavole multivista Muse e basi Hunyuan 3.1. Per lame e aghi si passa `--head-end max`: la scelta automatica prende l'estremo più largo, che qui può essere il manico.

### Regole della presa (22/12/2026)

- **Spessore.** Il pugno di Wren si chiude attorno a circa 4,5 cm. Le aste image-to-3D uscivano da 6 a 13 cm e la mano finiva dentro il legno: `scripts/slim_shaft.py` stringe il manico senza toccare lunghezza, UV e texture. Il test `test_sling_swing.gd` controlla le aste in uso e la fionda.
- **Nomi delle texture.** Le immagini dentro il GLB si chiamano `T_<Nome>_BC`, `_N`, `_R`, in PNG o WebP, mai JPG: la cache dei controlli automatici conserva solo `*_T_*.png` e `*_T_*.webp`, e un nome diverso fa fallire i test di tutti dopo l'unione.
- **Verso del filo.** Il filo guarda verso le nocche: +Y dell'osso `DEF-hand`, che è anche +Y dell'arma. Nei modelli interi si regola con `hero_roll_degrees`: 90 se il filo è su -X del GLB (lama del serpente e falcetto), -90 se è su +X. Il lato che taglia è quello con i dentelli, anche quando l'altro è una curva liscia (Valerio, 22/12/2026): va verso il nemico.
- **Fionda.** Il modello del 21/12 riproduceva l'intera tavola del concept (corda arrotolata, sacchetto, sassi sciolti): in mano copriva il pugno e sul fianco restava sospesa. `scripts/build_sling_hand.py` ne fa due versioni in Blender con gli stessi materiali: tesa e carica per la mano, con la mesh `Stone` separata e le ossa `SLING-1..4` mosse da `SlingSwing`; arrotolata e legata per il fianco (`--hip`).
- **Controllo.** `tools/godot/capture_grip.tscn` fotografa la mano da vicino da tre lati, per ogni arma e ogni vestito. Prove: `production/qa/evidence/wren-prese/`.

Comandi usati:

```
blender -b --python scripts/slim_shaft.py -- hero/wpn_hero_punt_pole.glb out.glb --shaft 0.046 --until 0.95 --fade 0.12 --head 0.72
blender -b --python scripts/slim_shaft.py -- hero/wpn_hero_marsh_fork.glb out.glb --shaft 0.044 --until 0.62 --fade 0.12 --head 0.85
blender -b --python scripts/slim_shaft.py -- hero/wpn_hero_halberd.glb out.glb --shaft 0.044 --until 0.5 --fade 0.15 --head 0.92
blender -b --python scripts/build_sling_hand.py -- hero/wpn_hero_sling_hand.glb
blender -b --python scripts/build_sling_hand.py -- hero/wpn_hero_sling.glb --hip
```

`slim_shaft.py` parte dal modello originale: non va eseguito due volte sullo stesso file.

## Armi delle terre (`regional/`, tavole 49-81, 23/12/2026)

Armi intere costruite in Blender senza crediti: ogni arma nelle finiture di tre terre (palude di **Stillmere**, **Eight Vales**, ghiaccio del **Floe**), più due pezzi unici (`floe_wrecker_pick`, tavola 80; `stillmere_warden_spear`, tavola 81). Nome del file: `wpn_<terra>_<arma>.glb`.

| Famiglia | Armi | In gioco |
| --- | --- | --- |
| Aste | `capped_spear`, `halberd`, `pitchfork`, `reed_spear`, `boathook`, `wrecker_pick`, `warden_spear` | `src/resources/weapons/regional/*.tres` |
| Lame | `scale_cleaver`, `reed_knife`, `sickle`, `bone_knife`, `cleaver` | come sopra |
| Fionde | `sack_sling`, `strap_sling`, `reed_sling`, `shell_sling`, `staff_sling` (al fianco) e `_hand` (tesa, con le ossa `SLING-1..4`) | come sopra |
| Archi | `longbow`, `recurve_bow`, `horn_bow`, `wrapped_bow`, `dark_bow`, shape key `Draw` | come sopra |
| Munizioni | `quiver_a..d`, `arrow_broad`, `arrow_blunt` | freccia sull'arco; faretre pronte |
| Magli | `barrel_mallet`, `beam_mallet`, `binders_mallet`, `pestle`, `root_club`, `stone_hammer` | `src/resources/weapons/regional/*.tres` |
| Mazzafrusti (con ossa per l'oscillazione) | `bell_flail`, `netted_stone`, `spiked_ball`, `threshing_bar`, `triple_sticks` | come sopra |
| Ganci | `anchor`, `bone_hook`, `chain_hook`, `harpoon`, `reel_grapnel` | come sopra |
| Gemelle | `awl`, `binding_knife`, `chisel`, `corded_knife`, `cutter`, `needle`, `pruning_hook`, `twin_sickle` | come sopra |
| Cinghia per portarle | `stow_frog` | `Weapon.stow_holder_path` |
| Balestre e dardi | `carved_crossbow`, `crank_crossbow`, `hunting_crossbow`, `lever_crossbow`, `light_crossbow`, `linden_crossbow`, `bolt` | come sopra |

- **In mano e riposte.** I mazzafrusti usano `*_hand.tscn` con `SlingSwing`, le balestre `CrossbowVisual` (corda e dardo). `stow_frog` (`scripts/regional_holder.py`) è la cinghia che tiene l'arma sulla schiena.
- **Come sono fatte.** `scripts/regional_kit.py` dà a ogni forma il legno, le legature, i collari e i pendagli della terra; `build_regional_weapons.py`, `regional_arms.py`, `regional_ranged.py` e `regional_uniques.py` disegnano le armi; `regional_export.py` scrive i GLB.
- **Materiali.** Stesso shader e stesse maschere dei pezzi modulari. Le 15 superfici 4K di `surfaces/` sono condivise; otto vengono da Material Maker (grafi in `surfaces/graphs/`). Colori e tessitura stanno nella tabella di `link_weapon_materials.py`.
- **Numeri.** Ogni arma prende i valori dai pezzi modulari indicati nella tabella di `make_regional_resources.py`: il bilanciamento resta in `src/resources/weapons/parts/`. Al banco, cambiando un pezzo, si torna ai pezzi modulari.
- **Fogli sottili** (stracci, piume, foglie): servono due facce chiuse sul bordo (`hem`), altrimenti il ricalcolo delle normali ne nasconde una.

```
python scripts/build_regional_weapons.py <cartella> [terra_arma | arma | famiglia ...]   # serve bpy
python assets/art/3d/weapons/scripts/link_weapon_materials.py                            # dalla radice, dopo l'import in Godot
python assets/art/3d/weapons/scripts/make_regional_resources.py                          # dalla radice
```

Confronti con le tavole: `production/qa/evidence/armi-regionali/`.

### Pezzi unici di Cedar Deep, Hollow Plains, Narrows e Scrivenhold (27/12/2026)

`cedar_marking_maul`, `plains_coulter_blade`, `narrows_line_caster` (con `narrows_bolt`), `scrivenhold_parted_dividers` (e `_off`, la metà della mano sinistra), dalle tavole in `assets/art/concept/weapons/`. Li disegna `scripts/land_uniques.py`.

- **Nome della terra in una parola** (`cedar`, `plains`): gli script dividono il nome al primo `_`.
- **Gemelle diverse**: `Weapon.off_hand_scene_path` è il modello della seconda metà; senza, la mano sinistra porta la stessa arma.
- **Materiali**: 19 nuovi in `src/resources/weapons/surfaces/`, tutti sulle superfici 4K già condivise.
- **Guardarle in gioco**: `tools/godot/weapon_sheet.tscn` (da ferme e in mano, in guardia, sulla schiena, nei colpi). Prove 13-15 in `production/qa/evidence/armi-regionali/`.

### Dove si trovano nel gioco (24/12/2026)

Luoghi, casse, botteghe e prezzi: `src/resources/weapons/regional/weapon_finds.json` (regole in `design/mechanics/armi-oggetti-valuta.md` §15).
Gli oggetti attorno (ceppo, zaino, cassa, banco, rastrelliera) sono in `../props/binder_kit/`, fatti da `scripts/build_binder_kit.py`.
Per rivederle sul posto: `tools/godot/capture_finds.gd`.

## Da fare

Mancano ancora il segno dei pezzi rodati (serve prima lo stato "rodato" nei dati) e i modelli definitivi delle tracce dei Warden.
