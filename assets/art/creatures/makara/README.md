# Makara (Stillmere, acque dolci): metodo fedele (D-051)

> **Rifatta il 21/12/2026 con la regola "Volto dalla base"** (skill `fedelta-riferimento` passo 5, E-22 in `docs/ERRORI.md`).
> La texture è cotta dalla base Hunyuan senza proiezione del concept e senza ridipinture: gli aloni attorno agli occhi
> nascevano da lì. Niente occhi modellati a parte: restano quelli dipinti della base, che coincidono con la forma.
> LOD0 100.000 tris, LOD1 e LOD2 al 50% e al 20%, texture 4K (BC, N, R, AO). Pipeline cloud `creature_pipeline.py --no-gpu`
> con la stessa configurazione e nessun ritocco. Primi piani del volto: `production/qa/evidence/creature-pipeline/rusalka-makara-fedeli/makara-volto-base-pulita.jpg`.
> I render di controllo e gli scatti in gioco li rifà il PC. La sezione qui sotto descrive la versione precedente.

Guardiano d'acqua composito, 1,7 m al garrese, 5 m di lunghezza: davanti zampe e testa d'elefante con mascella di
coccodrillo, proboscide arricciata e zanne corte; dietro corpo di pesce a squame con il bordo d'oro e ventaglio a coda
di pavone.

| File | Cosa |
| --- | --- |
| `makara.glb` | LOD0: corpo 100.000 tris + 2 occhi = 100.704 tris, 2 materiali, texture 4K |
| `makara_LOD1.glb`, `makara_LOD2.glb` | 50.704 e 20.704 tris (con gli occhi) |
| `makara.blend` | i tre LOD e gli occhi (`makara_Occhio_L/R`) |
| `textures/T_Makara_Occhi.png` | iride ambra #C98A2E |
| `scripts/01_coda_opaca.py` | roughness ≥ 0,92 sul ventaglio |
| `scripts/02_occhi_di_lato.py` | occhi ruotati di 50° verso l'esterno (stanno ai lati della testa) |
| `scripts/03_separa_facce_coplanari.py` | z-fight del LOD2 (1 coppia) |

## Come è fatto

1. Tavola Seedream 4K a griglia 2×2 (job aa246080, terzo tentativo), viste ritagliate alla stessa scala; base Hunyuan
   3.1 Pro (job 9af48b49), due sole zampe come da canone. Pipeline `tools/creature_pipeline/examples/makara/makara.toml`
   (100.000 tris, `height_mode = "length"`: 5 m di lunghezza).
2. Vista di fronte ricomposta: nella tavola il ventaglio sporge a destra, la sagoma non era centrata sulla testa e la
   proiezione dipingeva due facce. Scala dall'altezza e testa al centro, come la mesh.
3. Proiezione delle quattro viste con `--power 8` (con 3 fronte e fianchi si sovrapponevano), guardia, roughness con
   pavimento 0,6. Il bordo d'oro delle squame viene dalla proiezione.
4. Occhi: `face_eyes.py --iris "#C98A2E" --eyes "-0.250,1.314;0.238,1.304" --eye-r 0.026 --head-axis y`, posizione dal
   centro dei texel ambra dipinti, poi `02_occhi_di_lato.py`.
5. Ventaglio opaco (`01_coda_opaca.py`). Export Godot e QA PASS sui tre LOD.

## Scostamenti onesti

- **Occhi:** la vista di fronte e i profili non mettono l'occhio alla stessa altezza (circa 9 cm di differenza); il bulbo
  sta dove lo mette il fronte, nel profilo l'arcata dipinta resta un po' sopra.
- **Zanne:** sotto la zanna destra la base ha una seconda punta sottile (geometria Hunyuan).
- **ΔE00** (profilo): pelle della testa 3,7, squame 3,2, ventre 0,9, ventaglio 6,5 (più scuro: ora è opaco e il disegno
  ha le penne più chiare).

Evidenze: `production/qa/evidence/creature-pipeline/rusalka-makara-fedeli/`.
