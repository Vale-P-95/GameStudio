# Nue e Aigamuxa: stile C e scatti in Godot (22/12/2026)

| File | Cosa |
|---|---|
| `<id>_godot_gioco.jpg`, `<id>_godot_volto.jpg` | scatti in gioco a Cedar Deep (`tools/godot/creature_ingame_shots.gd`) |
| `<id>_c_34.jpg`, `<id>_c_laterale.jpg`, `<id>_c_stillmere.jpg`, `<id>_c_scala.jpg` | figura intera in stile C, contorno seppia sottile, con Wren di 1,70 m nella scala |
| `<id>_c_volto_fronte.jpg`, `<id>_c_volto_34.jpg` | primi piani in stile C, senza contorno sul viso |
| `aigamuxa_c_piedi_*.jpg` | primi piani dei piedi, dove l'aigamuxa ha gli occhi |
| `<id>_clay_volto_*.jpg` | stessi primi piani in clay, cioè la sola forma |

Comandi: `style_c_render.py -- nue render --face-mode davanti --face 0.3 --viso-senza-contorno --human` e
`style_c_render.py -- aigamuxa render --face 0.2 --feet 0.12 --human-az 20 --viso-senza-contorno --human`, in cloud con EEVEE.

## Cosa si vede

- Nue: volto pulito, occhi gialli al posto giusto, nessun alone né occhio doppio; zanne e volute nere leggibili. In gioco si legge bene accanto a Wren.
- Aigamuxa: gli occhi sui piedi hanno iride, pupilla, riflesso e palpebra, senza aloni. Dalla camera di gioco, a qualche metro, non si distinguono: sono piccoli sul collo del piede. Lo scatto automatico del volto in Godot mira agli occhi modellati e inquadra i piedi.
- Aigamuxa: i denti hanno riflessi verdolini, dalla texture della base.
