# Le otto creature con il volto dalla base: Blender e Godot (21/12/2026)

Tavola: `../in-gioco-volto-dalla-base-2026-12-21.jpg`. Per ogni creatura c'è il primo piano del volto in Godot e la
figura intera vista dalla camera di gioco (dietro a Wren). Ci sono Rusalka, Makara, Homo salvadego v2, Basilisco,
Haetae, Squonk, Sasabonsam e Tepegöz.

| File | Cosa |
|---|---|
| `<id>_godot_volto.jpg`, `<id>_godot_gioco.jpg` | scatti in gioco (`tools/godot/creature_ingame_shots.gd`); Stillmere per Rusalka e Makara, Cedar Deep per le altre |
| `<id>_c_volto_fronte.jpg`, `<id>_c_volto_34.jpg` | primi piani Blender in stile C, senza contorno sul viso |
| `<id>_clay_volto_*.jpg` | stessi primi piani in clay, cioè la sola forma |
| `<id>_c_34.jpg`, `<id>_c_laterale.jpg`, `<id>_c_<palette>.jpg` | figura intera in stile C |
| `<id>_color_*.jpg`, `<id>_clay_*.jpg` | render di controllo (`review_render.py`) |

Comando dei render in stile C: `style_c_render.py -- <id> <out> --face <f> --face-mode alto|davanti --viso-senza-contorno`.
- `alto` per i bipedi e il basilisco, con `--face` 0,14-0,16.
- `davanti` per Makara (0,16), Haetae (0,22) e Squonk (0,30): la testa sta sul davanti lungo -Y.

`--viso-senza-contorno` (nuovo) toglie il contorno a inchiostro dalla parte anteriore della testa. Senza, lo strato del
contorno usciva dalle pieghe di sopracciglia, palpebre e baffi e disegnava righe doppie attorno agli occhi (trovato
sull'Homo salvadego v2). L'opzione non tocca né la mesh né il GLB. Le renderizzazioni dell'Homo v2 sono nella sua
cartella `../homo-salvadego-v2/`.

## Cosa si vede

- In nessun primo piano ci sono aloni, occhi doppi o ciocche sul volto. Sono tutte texture delle basi Higgsfield così
  come sono.
- Rusalka ha occhiaie scure, ma sono dipinte così nella base. Tepegöz ha la palpebra rosso-rosa attorno all'occhio, ed
  è dipinta così nella base. Per la regola "volto dalla base" non le ho ritoccate. Se non vanno, si rigenera la base.
- Il Basilisco (25 cm) e lo Squonk (0,5 m) dalla camera di gioco quasi non si vedono: è la loro scala reale accanto a
  Wren.
