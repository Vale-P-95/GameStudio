# Homo salvadego (Foreste): v2, volto dalla base

Uomo selvatico delle montagne, 2,1 m, coperto di pelo bruno-grigio, barba lunghissima, cintura di corda con mazzi
d'erbe, clava di legno chiaro. Seconda versione (21/12/2026). La base è nuova, con il volto libero (fronte, occhi,
naso e guance scoperti, capelli e sopracciglia in masse compatte), e la regola "volto dalla base" vale da subito: sulla
testa niente proiezione del concept e niente ridipintura.

| File | Cosa |
| --- | --- |
| `homo_salvadego.glb` | LOD0: 88.058 tris, 1 materiale, texture 4K (BC, N, R, AO) |
| `homo_salvadego_LOD1.glb`, `homo_salvadego_LOD2.glb` | 44.028 e 17.610 tris |
| `homo_salvadego.blend` | i tre LOD |
| `homo_salvadego_rigged.glb` | LOD0 con 39 ossa e 14 clip, quello usato in gioco (vedi "Scheletro e clip") |
| `scripts/01_contorno_libero_sul_volto.py` | niente contorno a inchiostro sul viso nei render in stile C |
| `textures/` | base color cotta dalla base Higgsfield così com'è, roughness con pavimento 0,6 |

## Come è fatto

1. Tavola v2 con il volto libero e quattro viste: `assets/art/concept/creatures/homo-salvadego/homo_salvadego_v2_*`.
   Base Hunyuan 3.1 Pro (job 07732960) da fronte, retro e sinistra: la vista destra non mostra la clava. Testa dritta
   e volto pulito controllati sulla base prima di Blender.
2. Pipeline `tools/creature_pipeline/examples/homo_salvadego/homo_salvadego.toml`: 90.000 tris, con testa, mani e
   piedi protetti. Bake 4K della texture della base sulla mesh ridotta.
3. `fix_roughness.py --floor 0.6`: la media passa da 0,31 a 0,73. Lavora su tutta la mappa, quindi non lascia bordi.
4. Occhi: restano quelli dipinti della base, nessun bulbo modellato a parte.
5. Export Godot, check e QA (profilo game) PASS sui tre LOD. Il contorno seppia #4A3021 sottile viene dai render in
   stile C.
6. `scripts/01_contorno_libero_sul_volto.py`: il gruppo `Contorno_spessore` vale 0 sul volto. Senza, lo strato del
   contorno usciva dalle pieghe di sopracciglia, palpebre e baffi e disegnava righe doppie attorno agli occhi nel primo
   piano in stile C. La mesh e il GLB non cambiano.

I passi del vecchio modello non servono più e sono stati tolti: proiezione delle viste, ridipintura del volto, ciocche
e sopracciglia rifatte, occhi modellati. Restano nella storia di git.

## Scheletro e clip (23/12/2026)

Scheletro e pesi: `tools/creature_pipeline/blender/rig_piccolo_popolo.py` con `examples/homo_salvadego/homo_salvadego_rig.json`.
39 ossa: corpo, `club` rigida nella mano destra, `herb.L/R` alla cintura, sei ossa di barba e sei di capelli. La clava, la
barba e i capelli prendono solo la superficie attaccata a loro (`semi`), così il piede e i polpacci vicini restano fuori.

Clip: `tools/creature_pipeline/clip_selvatico.py`, 60 fps. In ciclo: `Idle` (10 s), `Study`, `Talk`, `Walk` (1,104 m/s, dal passo
catturato di Wren appesantito), `CarryIdle`, `SitIdle` (sedile a 0,50 m). Una volta: `Sniff`, `Teach`, `ClubUp`, `ClubDown`, `Scare`
(clava a terra a 1,02 s, urlo a 1,9 s), `Hit`, `Yield`, `StandUp`. Con la clava piantata la punta resta ferma nel mondo.

```
python tools/creature_pipeline/blender/rig_piccolo_popolo.py -- homo_salvadego.glb homo_salvadego_rig.json rig.blend
python tools/creature_pipeline/clip_selvatico.py rig_pesi.npz wren.npz clip.npz
python tools/creature_pipeline/blender/clip_scrivi.py -- rig.blend clip.npz anim.blend anim.glb
python tools/creature_pipeline/texture_per_godot.py anim.glb homo_salvadego_rigged.glb
```

Volto e texture non sono stati toccati. Il ritratto dei dialoghi (`assets/ui/portraits/wild_man.png`) è uno scatto di questo modello.

## Scostamenti onesti

- La clava è un pezzo unico con la mano: non è un oggetto separato come nella v1.
- I colori sono quelli della base, non tarati sul concept: la regola vieta di ridipingere la testa, e una correzione
  uniforme non serviva.

Evidenze: `production/qa/evidence/creature-pipeline/homo-salvadego-v2/`. Contiene i primi piani del volto della base
e della mesh ridotta (sola texture), i render Blender in stile C, gli scatti in gioco e la tavola
`volto-base-blender-godot.jpg`.
