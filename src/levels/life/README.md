# Vita degli ambienti

Quello che si muove in una terra anche quando Wren sta ferma. Tutto segue il vento unico (`WindField`, parametro globale `wind_field`), nasce al caricamento e non viene mai creato o tolto in vista.

| Cosa | Codice | Dati |
|---|---|---|
| Animali vicini (uccelli, lepri, pesci, granchi) | `src/levels/wildlife/` | `src/levels/wildlife/data/<terra>_wildlife.json` |
| Stormi alti, pulviscolo, sciami | `land_life.gd`, `sky_flock.gdshader`, `air_mote.gdshader` | `data/<terra>_life.json` |
| Stendardi, tende, insegne, lanterne, corde dei pezzi del kit | `src/levels/kit/kit_sway.gd`, `assets/art/shaders/kit_sway.gdshaderinc` | `src/levels/kit/data/sway/<terra>.json` |

Ogni voce ha un campo `why`: il motivo per cui quella cosa sta in quel posto. Senza motivo non si aggiunge.

## Animali vicini: `<terra>_wildlife.json`

`{"groups": [{"kind", "x", "z", "r", "count", "why"}]}`, da 1 a 12 animali per gruppo. I tipi sono in `wildlife_kinds.json`: songbird, squirrel, hare, hen, duck, trout, frog, butterfly, dragonfly, pigeon, gull, crow, bunting (zigolo delle nevi), snow_hare, carp, crab. Un gruppo è sveglio solo entro la portata del suo tipo (50 m). Tenere due o tre gruppi svegli insieme al massimo.

## Aria: `<terra>_life.json`

- `flocks`: uccelli che girano alti. `model` (gull_fly, crow_fly, pigeon_fly, kite_fly, crane_fly, songbird_fly), `at` [x, z], `above` (m sopra il terreno, sempre più alto di tetti e alberi), `ring` [semiassi in m], `heading` (gradi), `lap_seconds`, `count`, `stray` [largo, alto], `spread` (1 = tutto l'anello, 0,2 = in fila), `beating` (0,2 plana, 0,9 batte sempre), `scale`, `tints`, `hours`, `in_rain`, `shader` {flap_speed, flap_angle, wing_hinge}.
  Velocità sensata = giro dell'anello / lap_seconds: 6-12 m/s.
- `motes`: ciò che il vento porta attorno alla camera. `shape` (grain, seed, flake), `count` (≤ 220 in tutto), `box` [m], `size` [m], `colors`, `strength`, `carry` (m/s con una brezza), `fall` (m/s), `through`, `shine` (quanta luce tiene in ombra, 0-1: serve nel sottobosco), `wander`, `hours`, `in_rain`.
- `swarms`: nuvolette ferme in un posto (api sulle arnie, moscerini sull'acqua). `at`, `above`, `swarm` [raggio, altezza], `count` (≤ 30), `shape` insect o grain, `reach` (m), `size`, `colors`, `hours`.

## Pezzi che ondeggiano: `sway/<terra>.json`

`{"pieces": {"<pezzo>": [{"way", "low", "high", "hinge", "much", "heading"?, "cloth"?}]}}`, al massimo 10 parti per pezzo.

- `low`, `high`: scatola nei metri del pezzo che contiene **solo** la parte mobile (`python tools/pipelines/kit_parts.py <pezzo>` elenca le parti staccate del modello; allargare di 1-2 cm).
- `hinge`: il punto o il bordo che resta fermo.
- `heading`: direzione in gradi attorno all'asse Y (0 = +X, 90 = −Z). Senza, la parte segue il vento.
- `cloth`: `true` su una parte quando la superficie dei panni (`M_HP_HouseCloth`) del pezzo va mossa con queste scatole. Senza, i panni tengono il loro movimento e le scatole muovono solo il resto. Le scatole devono allora coprire tutta la stoffa.

| `way` | Per | `much` |
|---|---|---|
| `hang` | stoffa appesa dal bordo alto; `heading` = perpendicolare al telo | metri di corsa dell'orlo (0,10-0,30) |
| `wall` | stendardo contro un muro; `heading` = verso fuori dal muro | 0,05-0,15 |
| `flag` | bandiera sull'asta; `hinge` sull'asta. Senza `heading` gira col vento, con `heading` resta dov'è e ondeggia | ampiezza dell'onda (0,05-0,15) |
| `swing` | cosa rigida appesa: insegna (`heading` = direzione del braccio, l'asse), lanterna o campanella (senza) | radianti (0,05-0,25) |
| `span` | corda o festone fra due capi | 0,03-0,12 |
| `spin` | cerchio o girandola; `heading` = asse orizzontale, senza = verticale | radianti al secondo |

Foto di controllo: `tools/godot/sway_shots.gd`. Solo i pezzi elencati usano la variante mossa degli shader: gli altri non costano nulla in più.

## Suoni della natura (`sounds`)

Vento nella vegetazione, animali lontani e legno vecchio, con il punto di provenienza. Ogni voce
ha `sound` (uno di `AirSounds.NATURE_LOOPS` o `NATURE_NOW_AND_THEN`), `height` in metri sopra il
suolo e i luoghi: `pieces` (inizio del nome dei pezzi) oppure `lines` del layout con `step`.
Volumi, portata e pause sono in `src/levels/audio/air_sounds.gd`.
