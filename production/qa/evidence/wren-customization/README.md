# Evidenze: personalizzazione di Wren

| File | Cosa mostra | Come si rigenera |
| --- | --- | --- |
| `01-schermata-personalizzazione.png` | Schermata "Binder's bench": famiglia Pole, roncola, pertica di frassino, colla e corda, statistiche e Wren sul piatto girevole | `xvfb-run` con lavapipe, `godot --path . --write-movie <out>.png --quit-after 30 res://src/ui/customization/customization_screen.tscn` |

Render di presentazione dei sei look: `assets/art/concept/characters/wren/looks/`, generati con `tools/godot/render_wren_looks.tscn -- <cartella>`.
Test: `tests/unit/ui/test_customization_model.gd`, `tests/integration/ui/test_customization_screen.gd`.
| `02-innesti-bloccati.png` | Menu di un innesto: quelli che aspettano una riga del Bestiario o un esito sono grigi, con la categoria della riga o l'esito mancante | script temporaneo che apre il menu `Graft1` della schermata e salva il viewport |
| `03-impugnatura-asta.png` | Wren nella schermata con l'idle d'impugnatura dell'asta (impugnatura a pugno, due mani) | come `01` |
| `04-schermata-con-usura.png` | Schermata con la nuova voce "Land wear" | come `01` |
