# Basajaun (Cedar Deep): metodo fedele (D-051)

Signore dei boschi basco, circa 3,5 m. Questa è la versione rifatta con il metodo nuovo (skill
`fedelta-riferimento`), al posto di quella del 21/12 mattina (base da un solo riferimento, occhi 3D, pelo allungato
a mano). Prima creatura su cui girano gli script della skill.

## Cosa c'è

| File | Cosa |
| --- | --- |
| `basajaun.glb` | LOD0, 88.028 tris, 1 materiale, texture 4K (BC proiettata, normal, ORM) |
| `basajaun_LOD1.glb`, `basajaun_LOD2.glb` | 44.014 e 17.604 tris, stessa texture |
| `basajaun.blend` | scena con i tre LOD e il materiale |
| `textures/T_Basajaun_BC.png` | base color 4K proiettata dalle quattro viste |
| `scripts/05_hair_card.py` | prova di barba, capelli e ciocche in hair card: **scartata**, vedi sotto |
| `scripts/01`–`04` | ritocchi del metodo vecchio, non usati in questa versione |

Prove e confronti: `production/qa/evidence/creature-pipeline/basajaun-fedele/` (confronto_viste.jpg, primi_piani.jpg,
colori.md, mappa di copertura, prova hair card scartata, prova di proiezione con i fianchi a 90°).

## Come è fatto

1. **Viste:** quattro viste Seedream (fronte, retro, due "profili" che in realtà sono 3/4), 6 crediti.
2. **Base:** Hunyuan 3.1 Pro da quattro viste, 500k facce, PBR (job 2c3c431b, 22 crediti). GLB grezzo fuori dal repo.
3. **Pipeline:** `tools/creature_pipeline/examples/basajaun/basajaun.toml`: 90.000 tris di obiettivo, base ruotata di
   36° con `rotate_z.py` (guardava di sbieco rispetto alla vista di fronte). Il mantello di pelo della base arriva già
   al ginocchio come nelle viste, quindi niente ritocco del pelo.
4. **Proiezione** (`project_reference.py`, in due passate, alfa delle viste stretta di 5 px):
   prima i due profili da soli, poi fronte e retro sopra (`--base` = risultato della prima, `--power 2`).
5. **Confronto:** `render_views.py` (Khronos PBR Neutral, look None, sole caldo morbido da sinistra in alto) con la
   stessa inquadratura delle viste; `color_check.py`: ΔE00 2,4–4,3 su nove zone, tutte sotto la soglia di 5.

## Scostamenti onesti dalle viste

- **Fronte e retro** sono quasi identici alle viste: volto, barba, trecce e rametti dipinti tornano nitidi.
- **Fianchi:** le viste laterali sono 3/4 e non profili, quindi sul fianco puro il colore è giusto (bruno e
  muschio) ma il disegno delle ciocche è più impastato che davanti e dietro.
- **Barba, capelli, ciocche e rametti restano dipinti sulla mesh**, non in geometria. Le hair card generate con
  `groom.py` (8.570 tris in quella prova) sopra la texture proiettata sembravano paglia appiccicata: è proprio
  l'effetto posticcio che Valerio non vuole. Le ho tolte. Le card vere vanno disegnate ciocca per ciocca (curve
  guida a mano o "Hair Cards from Curves"), con un atlas preso dalle viste: lavoro manuale, non automatico.
- **Occhi:** dipinti dalla proiezione (nessun bulbo 3D): di fronte sono quelli della vista; non si muovono.
- **Mani e piedi:** la geometria della base è più tozza delle viste (mano più stretta e più in fuori, dita dei piedi
  meno separate); il colore è giusto (mano ΔE00 2,7).
- Il render è un poco più saturo nei bruni (ΔC* circa +5), sotto soglia.

## Correzione volto in gioco (21/12)

In Godot, con la camera alta e di lato, le ciocche sottili che pendevano davanti a occhi e guance si staccavano dal viso
e, dipinte con la pelle dalla vista di fronte, sembravano un velo trasparente con la faccia sopra. Non dipendeva da
luci, ombre, SSAO o cull (provato una cosa alla volta). `scripts/06_ciocche_davanti_al_volto.py` riporta al colore della
base Hunyuan le ciocche rimaste (31.456 texel), `scripts/07_ciocche_via_dal_volto.py` toglie dalla mesh le ciocche che
attraversano il viso (LOD0 461 facce, LOD1 162; LOD2 invariato), come nella tavola, che ha il viso libero.
Export e QA PASS sui tre LOD. Prova: `production/qa/evidence/creature-pipeline/volti-prima-dopo-2026-12-21.jpg`.

## Secondo giro del volto (21/12)

La causa vera: la testa della mesh guarda -Y ruotata di circa 35° verso +X, mentre la vista di fronte del concept era
stata proiettata lungo -Y. Naso, occhi e bocca dipinti cadevano accanto a quelli modellati (il naso dipinto sulla
guancia, capelli dipinti su meta' viso). `scripts/08_volto_libero.py --yaw 35` toglie le ciocche e i riccioli davanti a
fronte, occhi, naso e guance lungo la direzione vera del viso (LOD0 1262 facce, LOD1 620); `scripts/09_volto_riproiettato.py`
riproietta la vista di fronte lungo la stessa direzione, facendo coincidere occhi, naso e bocca del concept con quelli
modellati. Negli scatti in gioco la testa girata guarda il giocatore (`YAW_TESTA` in `tools/godot/creature_ingame_shots.gd`).
Export e QA PASS sui tre LOD. Prova: `production/qa/evidence/creature-pipeline/volti-secondo-giro-2026-12-21.jpg`.
