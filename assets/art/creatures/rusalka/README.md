# Rusalka (Stillmere, acque dolci): metodo fedele (D-051)

> **Rifatta il 21/12/2026 con la regola "Volto dalla base"** (skill `fedelta-riferimento` passo 5, E-22 in `docs/ERRORI.md`).
> La texture è cotta dalla base Hunyuan senza proiezione del concept e senza ridipinture: gli aloni attorno agli occhi
> nascevano da lì. Niente occhi modellati a parte: restano quelli dipinti della base, che coincidono con la forma.
> LOD0 88.026 tris, LOD1 e LOD2 al 50% e al 20%, texture 4K (BC, N, R, AO). Pipeline cloud `creature_pipeline.py --no-gpu`
> con la stessa configurazione e nessun ritocco. Primi piani del volto: `production/qa/evidence/creature-pipeline/rusalka-makara-fedeli/rusalka-volto-base-pulita.jpg`.
> I render di controllo e gli scatti in gioco li rifà il PC. La sezione qui sotto descrive la versione precedente.

Spirito d'acqua di una ragazza morta giovane, 1,6 m, capelli verde acqua fino alle caviglie, veste di lino bianca,
piedi nudi, foglie di betulla nei capelli (una sola con il riflesso d'oro).

| File | Cosa |
| --- | --- |
| `rusalka.glb` | LOD0: corpo 88.026 tris + 2 occhi = 88.730 tris, 2 materiali, texture 4K |
| `rusalka_LOD1.glb`, `rusalka_LOD2.glb` | 44.716 e 18.308 tris (con gli occhi) |
| `rusalka.blend` | i tre LOD e gli occhi (`rusalka_Occhio_L/R`) |
| `textures/T_Rusalka_BC.png` | base color proiettata dalle quattro viste |
| `textures/T_Rusalka_Occhi.png` | iride grigio-verde #5F8A70 |
| `scripts/01_foglie_una_sola_doro.py` | una sola foglia resta d'oro, le altre giallo-verdi |
| `scripts/02_volto_dal_fronte.py` | viso dalla sola vista di fronte |

## Come è fatta

1. Tavola Seedream 4K (job cfc8a556), base Hunyuan 3.1 Pro da 4 viste (job 9c24852e); pipeline
   `tools/creature_pipeline/examples/rusalka/rusalka.toml` (90.000 tris, testa, mani e piedi protetti).
2. Profili riallineati (`.claude/skills/fedelta-riferimento/scripts/riallinea_vista.py`): stessa scala dall'altezza e il
   naso del disegno sul naso della mesh. Senza, i capelli allungavano la sagoma all'indietro e la proiezione dipingeva
   un secondo profilo sulla guancia.
3. Proiezione in due passate (fianchi `--power 6`, poi fronte e retro `--power 3`), guardia (`--schiarite 10`), viso
   dalla sola vista di fronte (`02_volto_dal_fronte.py`), roughness con pavimento 0,6 (media 0,21 → 0,69).
4. Foglie: la tavola le ha tutte dorate. `01_foglie_una_sola_doro.py` raggruppa i texel dorati per vicinanza 3D, tiene
   d'oro una foglia sola (davanti, a sinistra della testa) e porta le altre al giallo-verde.
5. Occhi: `face_eyes.py --iris "#5F8A70" --eyes "-0.0541,1.4413;0.0372,1.4424" --eye-r 0.012 --eye-depth 1.4`.
6. Export Godot e QA PASS sui tre LOD.

## Scostamenti onesti

- **Veste:** larga e dritta come nella tavola (non aderente); è un pezzo unico con il corpo (niente simulazione di stoffa).
- **ΔE00:** pelle 1,1, capelli 0,7, veste 1,3, orlo 5,2 e piedi 5,0 (il render è un poco più chiaro della vista).
- Sotto l'occhio destro resta una sottile riga scura dipinta dalla vista; i capelli hanno il 5% di UV sovrapposte
  (avviso della pipeline).

Evidenze: `production/qa/evidence/creature-pipeline/rusalka-makara-fedeli/`.
